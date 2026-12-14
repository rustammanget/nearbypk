"""
NearbyPK - a tool-calling agent (LangGraph) that finds hospitals, mosques, schools and parks
around a Google Plus Code (or an ordinary address) and lists the nearest ones with real distances.

How it works
  - The LLM (Gemini) is the agent. It decides which tool to call next and when to stop.
  - Tools (plain Python):   locate()              Plus Code / address -> latitude, longitude
                            find_places()         OpenStreetMap (Overpass) search around the point
                            get_road_distances()  road distance + minutes by car (OSRM)
  - The agent loop is a LangGraph StateGraph:  agent -> (tool calls?) -> tools -> agent -> ... -> END
  - Every number on the page comes from a tool. The LLM only chooses steps and writes a short summary.
  - Guard rails: step limit, search radius limit (10 km), tool errors are returned to the agent as text
    so it can retry or explain, and results are sorted by Python, not by the model.

Needs `llm` (Gemini chat model) from the setup cell, and UI_HTML (the page HTML text).
"""
import re, json, math, time, threading, uuid, logging
from datetime import datetime, timezone, timedelta
from typing import TypedDict, Annotated, Literal

import subprocess, sys
def _ensure_packages():
    """Make sure the packages import cleanly. If not, install/upgrade them together and ask for a restart."""
    bad = []
    for module, pip_name in [("requests", "requests"), ("flask", "flask"), ("langgraph", "langgraph"),
                             ("langchain_core", "langchain-core"), ("langchain_google_genai", "langchain-google-genai")]:
        try:
            __import__(module)
        except Exception:                      # missing package or a version mismatch
            bad.append(pip_name)
    if bad:
        print("Fixing packages:", ", ".join(bad), "... this takes 1 to 2 minutes.")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "langchain-core",
                        "langchain-google-genai", "langgraph", "flask", "requests"], check=True)
        raise SystemExit("Packages were installed or upgraded. Now click Runtime > Restart session, "
                         "then run the UI cell and this cell again.")
_ensure_packages()

import requests
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

# ============================== settings ==============================
COUNTRY = "pk"                     # bias address search to this country (ISO code)
RADIUS_STEPS = [1000, 2000, 5000, 10000]
MAX_RADIUS = 10000                 # metres; the agent may never search wider than this
SHOW_PER_CAT = 5                   # places shown per category
ROAD_CANDIDATES = 6                # nearest N (straight line) per category get a road distance
MAX_STEPS = 14                     # agent turns before we stop it
MAX_OVERPASS_CALLS = 12            # search calls per run
UA = {"User-Agent": "NearbyPK-learning-project/1.0 (portfolio demo)"}
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
CATS = {
    "hospital": ("Hospital", ['["amenity"="hospital"]', '["healthcare"="hospital"]']),
    "mosque":   ("Mosque",   ['["amenity"="place_of_worship"]["religion"="muslim"]', '["building"="mosque"]']),
    "school":   ("School",   ['["amenity"="school"]']),
    "park":     ("Park",     ['["leisure"="park"]']),
}
PKT = timezone(timedelta(hours=5))

# ============================== Plus Code (Open Location Code) ==============================
ALPHA = "23456789CFGHJMPQRVWX"
PC_RE = re.compile(r"(?<![A-Za-z0-9])([23456789CFGHJMPQRVWX]{2,8}\+[23456789CFGHJMPQRVWX]{0,7})(?![A-Za-z0-9])", re.I)

def pc_decode(code):
    """Full Plus Code -> (lat, lon) centre of its area."""
    c = code.upper().replace("+", "").rstrip("0")
    lat, lon, res = -90.0, -180.0, 20.0
    pairs = c[:10]
    for i in range(0, len(pairs) - 1, 2):
        lat += ALPHA.index(pairs[i]) * res
        lon += ALPHA.index(pairs[i + 1]) * res
        if i + 2 < len(pairs):
            res /= 20.0
    lat_res = lon_res = res
    for ch in c[10:15]:
        d = ALPHA.index(ch)
        lat_res /= 5.0; lon_res /= 4.0
        lat += (d // 4) * lat_res; lon += (d % 4) * lon_res
    return lat + lat_res / 2, lon + lon_res / 2

def pc_encode(lat, lon):
    """(lat, lon) -> 10-digit Plus Code, e.g. '8FVC9G8F+6W'."""
    lat = min(max(lat, -90.0), 90.0 - 1e-6)
    latv = int(math.floor((lat + 90.0) * 8000 + 1e-7))
    lonv = int(math.floor(((lon + 180.0) % 360.0) * 8000 + 1e-7))
    la, lo = [], []
    for _ in range(5):
        la.append(latv % 20); latv //= 20
        lo.append(lonv % 20); lonv //= 20
    s = "".join(ALPHA[a] + ALPHA[b] for a, b in zip(la[::-1], lo[::-1]))
    return s[:8] + "+" + s[8:]

def pc_recover(short, ref_lat, ref_lon):
    """Short code like '8J2F+QX' + a nearby reference point -> full-code centre."""
    short = short.upper()
    plus = short.index("+")
    pad = 8 - plus
    res = 20.0 ** (2 - pad / 2)
    edge = res / 2
    full = pc_encode(ref_lat, ref_lon)[:pad] + short
    lat, lon = pc_decode(full)
    if ref_lat + edge < lat and lat - res >= -90: lat -= res
    elif ref_lat - edge > lat and lat + res <= 90: lat += res
    if ref_lon + edge < lon: lon -= res
    elif ref_lon - edge > lon: lon += res
    return lat, lon

def pc_is_full(code):
    c = code.upper()
    if "+" not in c or c.index("+") != 8: return False
    body = c.replace("+", "")
    if any(ch not in ALPHA for ch in body) or len(body) < 10: return False
    return ALPHA.index(body[0]) <= 8 and ALPHA.index(body[1]) <= 17

# ============================== distances ==============================
def haversine(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

# ============================== network helper (tests replace this) ==============================
def _http(method, url, **kw):
    r = requests.request(method, url, headers=UA, timeout=kw.pop("timeout", 45), **kw)
    r.raise_for_status()
    return r.json()

def geocode(text):
    got = _http("GET", "https://nominatim.openstreetmap.org/search",
                params={"q": text, "format": "json", "limit": 1, "countrycodes": COUNTRY, "accept-language": "en"})
    time.sleep(1.1)       # Nominatim allows 1 request per second
    if not got: return None
    return float(got[0]["lat"]), float(got[0]["lon"]), got[0].get("display_name", text)

def overpass_query(lat, lon, radius, category):
    parts = "".join(f"nwr{f}(around:{radius},{lat:.6f},{lon:.6f});" for f in CATS[category][1])
    q = f"[out:json][timeout:40];({parts});out center tags;"
    last = None
    for url in OVERPASS:
        try:
            return _http("POST", url, data={"data": q}, timeout=60).get("elements", [])
        except Exception as e:
            last = e; time.sleep(2)
    raise RuntimeError(f"Overpass search failed: {type(last).__name__}")

def osrm_table(origin, dests):
    coords = ";".join(f"{lo:.6f},{la:.6f}" for la, lo in [origin] + dests)
    got = _http("GET", f"https://router.project-osrm.org/table/v1/driving/{coords}",
                params={"sources": 0, "annotations": "distance,duration"})
    if got.get("code") != "Ok": raise RuntimeError("OSRM: " + str(got.get("code")))
    return got["distances"][0][1:], got["durations"][0][1:]

# ============================== per-run memory (what tools found) ==============================
SESSION = {}
def new_session():
    SESSION.clear()
    SESSION.update(origin=None, places={c: [] for c in CATS}, radius={}, trace=[], steps=0, calls=0, road_note="")

def _clean(s): return re.sub(r"\s+", " ", str(s or "")).strip()

# ============================== tools ==============================
@tool
def locate(query: str) -> str:
    """Turn what the user typed into coordinates. Accepts a Google Plus Code (full, like '8FVC9G8F+6W', or short, like '8J2F+QX Lahore' which needs a city or area name) or an ordinary address or place name. Returns latitude, longitude and how it was resolved. Call this first."""
    q = _clean(query)
    m = PC_RE.search(q)
    if m:
        token = m.group(1).upper()
        rest = _clean((q[:m.start()] + " " + q[m.end():]).strip(" ,;-"))
        plus = token.index("+")
        if pc_is_full(token):
            lat, lon = pc_decode(token)
            SESSION["origin"] = {"lat": lat, "lon": lon, "label": token, "method": "Full Plus Code decoded directly"}
            return json.dumps({"lat": round(lat, 6), "lon": round(lon, 6), "method": "full plus code"})
        if plus in (2, 4, 6) and all(ch in ALPHA + "+" for ch in token):
            if not rest:
                return "Error: this is a short Plus Code, so it needs a city or area name as well (for example '8J2F+QX Lahore'). Ask the user for it."
            g = geocode(rest)
            if not g: return f"Error: could not find '{rest}' on the map. Ask the user for a clearer city or area name."
            lat, lon = pc_recover(token, g[0], g[1])
            SESSION["origin"] = {"lat": lat, "lon": lon, "label": f"{token} {rest}",
                                 "method": f"Short Plus Code completed using the location of '{rest}'"}
            return json.dumps({"lat": round(lat, 6), "lon": round(lon, 6), "method": f"short plus code + '{rest}'"})
    g = geocode(q)
    if not g: return "Error: could not find that address. Ask the user for a Plus Code or a more exact address."
    SESSION["origin"] = {"lat": g[0], "lon": g[1], "label": g[2], "method": "Address searched on OpenStreetMap (Nominatim)"}
    return json.dumps({"lat": round(g[0], 6), "lon": round(g[1], 6), "method": "address search", "matched": g[2]})

@tool
def find_places(category: Literal["hospital", "mosque", "school", "park"], radius_m: int = 1000) -> str:
    """Search OpenStreetMap for one category of place around the located point. Returns how many were found and the 5 nearest by straight-line distance. Start with radius_m=1000. If fewer than 3 are found, call again with a bigger radius (2000, then 5000, then 10000 which is the maximum)."""
    o = SESSION.get("origin")
    if not o: return "Error: call locate first."
    if SESSION["calls"] >= MAX_OVERPASS_CALLS: return "Error: search limit for this run reached. Finish with what you have."
    SESSION["calls"] += 1
    radius = int(min(max(int(radius_m), 200), MAX_RADIUS))
    els = overpass_query(o["lat"], o["lon"], radius, category)
    seen, out = [], []
    for e in els:
        la = e.get("lat") or (e.get("center") or {}).get("lat")
        lo = e.get("lon") or (e.get("center") or {}).get("lon")
        if la is None or lo is None: continue
        tags = e.get("tags", {})
        name = _clean(tags.get("name") or tags.get("name:en") or "")
        key = (name.lower(), round(la, 3), round(lo, 3)) if name else (e["type"], e["id"])
        if key in seen: continue
        seen.append(key)
        out.append({"id": f'{e["type"]}/{e["id"]}', "name": name or f"Unnamed {CATS[category][0].lower()}",
                    "name_ur": _clean(tags.get("name:ur", "")), "lat": la, "lon": lo,
                    "straight_m": round(haversine(o["lat"], o["lon"], la, lo)),
                    "road_m": None, "road_min": None})
    out.sort(key=lambda p: p["straight_m"])
    SESSION["places"][category] = out
    SESSION["radius"][category] = radius
    return json.dumps({"category": category, "radius_m": radius, "found": len(out),
                       "nearest": [{"name": p["name"], "straight_m": p["straight_m"]} for p in out[:5]]})

@tool
def get_road_distances(profile: str = "driving") -> str:
    """Add real road distance and minutes by car to the nearest candidates in every category that has been searched. Call this once, after all searches are finished."""
    o = SESSION.get("origin")
    if not o: return "Error: call locate first."
    cand = [p for c in CATS for p in SESSION["places"][c][:ROAD_CANDIDATES]]
    if not cand: return "Error: no places found yet, nothing to measure."
    try:
        dist, dur = osrm_table((o["lat"], o["lon"]), [(p["lat"], p["lon"]) for p in cand])
    except Exception as e:
        SESSION["road_note"] = "Road distance service was unavailable, so only straight-line distances are shown."
        return f"Error: road distance service failed ({type(e).__name__}). Straight-line distances will be used."
    ok = 0
    for p, d, t in zip(cand, dist, dur):
        if d is not None:
            p["road_m"] = round(d); p["road_min"] = max(1, round((t or 0) / 60)); ok += 1
    return f"Road distances added for {ok} of {len(cand)} places."

TOOLS = [locate, find_places, get_road_distances]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}

SYSTEM = """You are a careful location assistant. The user gives a Google Plus Code or an address.
Your job: find the nearest hospitals, mosques, schools and parks and report them.

Work in this order:
1. Call locate with exactly what the user typed. If it returns an Error, explain it to the user in one or two sentences and stop (do not guess a location).
2. Call find_places once for each of: hospital, mosque, school, park, starting with radius_m=1000. You may request all four at once.
3. If a category returns fewer than 3 places, search that category again with the next radius (2000, 5000, 10000). Never go above 10000. If it is still empty at 10000, accept that.
4. Call get_road_distances once, after all searching is finished.
5. Write a short final answer (2 to 4 plain sentences) saying what is closest in each category. Use only numbers that tools returned. Do not invent places or distances. Do not repeat the full lists; the page shows them."""

# ============================== the agent (LangGraph) ==============================
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

def text_of(msg):
    c = getattr(msg, "content", "")
    if isinstance(c, list):
        c = " ".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c)
    return _clean(c)

def agent_node(state):
    SESSION["steps"] += 1
    last = None
    for attempt in range(3):
        try:
            return {"messages": [AGENT_LLM.invoke(state["messages"])]}
        except Exception as e:
            last = e; time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"The AI model could not be reached: {type(last).__name__}")

def tools_node(state):
    msgs = []
    for call in state["messages"][-1].tool_calls:
        name, args = call["name"], call.get("args", {}) or {}
        try:
            res = str(TOOLS_BY_NAME[name].invoke(args))
        except Exception as e:
            res = f"Error: {type(e).__name__}: {str(e)[:160]}"
        SESSION["trace"].append({"tool": name, "args": args, "result": res[:400]})
        msgs.append(ToolMessage(content=res, tool_call_id=call["id"], name=name))
    return {"messages": msgs}

def route(state):
    last = state["messages"][-1]
    if getattr(last, "tool_calls", None) and SESSION["steps"] < MAX_STEPS:
        return "tools"
    return END

def build_graph():
    g = StateGraph(AgentState)
    g.add_node("agent", agent_node)
    g.add_node("tools", tools_node)
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    g.add_edge("tools", "agent")
    return g.compile()

try:
    llm                                   # normally created by the setup cell
except NameError:                         # setup cell not run in this runtime: build it here
    import os
    from google.colab import userdata
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
    except ImportError:
        raise SystemExit("Package versions do not match. Click Runtime > Restart session, then run the UI cell and this cell again.")
    _key = None
    for _n in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
        try:
            _key = userdata.get(_n)
            if _key: break
        except Exception:
            pass
    if not _key:
        raise SystemExit("Add a Colab secret named GOOGLE_API_KEY (or GEMINI_API_KEY) and switch on notebook access.")
    os.environ["GOOGLE_API_KEY"] = _key
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    print("llm was missing, created it from your Colab secret.")

AGENT_LLM = llm.bind_tools(TOOLS)
graph = build_graph()

# ============================== result building (Python, not the model) ==============================
def fmt_args(a): return ", ".join(f"{k}={v}" for k, v in a.items())

def build_result(query, final_text):
    o = SESSION["origin"]
    cats = []
    for key, (label, _) in CATS.items():
        found = SESSION["places"][key]
        top = found[:ROAD_CANDIDATES]
        have_road = bool(top) and all(p["road_m"] is not None for p in top)
        shown = sorted(top, key=lambda p: p["road_m"] if have_road else p["straight_m"])[:SHOW_PER_CAT]
        cats.append({"key": key, "label": label, "searched": key in SESSION["radius"],
                     "radius_m": SESSION["radius"].get(key), "found": len(found),
                     "sorted_by": "road" if have_road else "straight",
                     "places": [{**p, "osm": "https://www.openstreetmap.org/" + p["id"]} for p in shown]})
    return {
        "version": 1, "query": query,
        "origin": ({**o, "lat": round(o["lat"], 6), "lon": round(o["lon"], 6),
                    "plus_code": pc_encode(o["lat"], o["lon"])} if o else None),
        "summary": final_text,
        "categories": cats,
        "trace": [{"tool": t["tool"], "args": fmt_args(t["args"]), "result": t["result"]} for t in SESSION["trace"]],
        "steps": SESSION["steps"],
        "road_note": SESSION["road_note"],
        "generated_at": datetime.now(PKT).isoformat(timespec="minutes"),
    }

def run_nearby(query, progress=None):
    say = progress or (lambda s: None)
    query = _clean(query)[:200]
    new_session()
    say("Reading your input")
    msgs = [SystemMessage(content=SYSTEM), HumanMessage(content=query)]
    final = None
    for st in graph.stream({"messages": msgs}, stream_mode="values", config={"recursion_limit": 60}):
        final = st
        last = st["messages"][-1]
        if getattr(last, "tool_calls", None):
            say("Agent calls: " + ", ".join(f'{c["name"]}({fmt_args(c.get("args") or {})})' for c in last.tool_calls))
        elif last.__class__.__name__ == "ToolMessage":
            say("Tool finished: " + last.name)
    final_text = text_of(final["messages"][-1]) if final else ""
    if final and final["messages"][-1].__class__.__name__ == "ToolMessage":
        final_text = ""
    res = build_result(query, final_text)
    with open("nearby_results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res

# ======================= web server (the page opens from here) =======================
from flask import Flask, request, jsonify, Response
from werkzeug.serving import make_server
try:
    UI_HTML
except NameError:
    raise SystemExit("UI_HTML is missing: run the UI cell first.")

PORT = 8766
PAGE = ("<!doctype html><html lang='en'><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>") + UI_HTML
try:
    RUNS
except NameError:
    RUNS = []
JOBS = {}
_RUN_LOCK = threading.Lock()
web = Flask("nearby_pk")
logging.getLogger("werkzeug").setLevel(logging.ERROR)

@web.get("/")
def _index(): return Response(PAGE, mimetype="text/html")

@web.get("/api/runs")
def _runs(): return jsonify(RUNS[-1:])

def _worker(jid, query):
    job = JOBS[jid]
    try:
        res = run_nearby(query, lambda s: job["log"].append(s))
        RUNS[:] = [res]
        job.update(state="done", result=res)
    except Exception as e:
        print("Run failed:", type(e).__name__, str(e)[:200])
        job.update(state="error", error=f"{type(e).__name__}: {str(e)[:160]}")
    finally:
        _RUN_LOCK.release()

@web.post("/api/start")
def _start():
    q = _clean((request.get_json(silent=True) or {}).get("query", ""))
    if len(q) < 3: return jsonify(error="Type a Plus Code or an address."), 400
    if not _RUN_LOCK.acquire(blocking=False):
        return jsonify(error="Another search is still running. Wait for it to finish."), 409
    jid = uuid.uuid4().hex[:10]
    JOBS[jid] = {"state": "running", "log": [], "t0": time.time()}
    threading.Thread(target=_worker, args=(jid, q), daemon=True).start()
    return jsonify(id=jid)

@web.get("/api/status")
def _status():
    job = JOBS.get(request.args.get("id", ""))
    if not job: return jsonify(state="error", error="Unknown job. The Colab runtime may have restarted."), 404
    out = {"state": job["state"], "log": job["log"], "elapsed": int(time.time() - job["t0"])}
    if job["state"] == "done": out["result"] = job["result"]
    if job["state"] == "error": out["error"] = job["error"]
    return jsonify(out)

try:
    _SRV.shutdown(); time.sleep(1)
except Exception:
    pass
_SRV = make_server("0.0.0.0", PORT, web, threaded=True)
threading.Thread(target=_SRV.serve_forever, daemon=True).start()

link = None
try:
    from google.colab.output import eval_js
    link = eval_js(f"google.colab.kernel.proxyPort({PORT})")
except Exception as e:
    print("Could not create the link automatically:", str(e)[:100])
if link:
    if not link.endswith("/"): link += "/"
    from IPython.display import display, HTML
    display(HTML(f'<div style="font-size:18px;padding:12px">🔗 <a href="{link}" target="_blank">Open NearbyPK</a></div>'))
    print("Link:", link)
else:
    print(f"Not running in Colab: open http://localhost:{PORT} in a browser.")
print("Keep this cell running. If you stop it, the page stops working.")
