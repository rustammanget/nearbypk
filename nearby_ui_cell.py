# UI cell: run once. It stores the page design in the variable UI_HTML.
UI_HTML = r'''<title>NearbyPK</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Noto+Nastaliq+Urdu:wght@400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<style>
:root{--bg:#faf6f2;--surface:#ffffff;--ink:#241a12;--ink2:#55483e;--ink3:#7b6c60;--line:#e6d9cd;--accent:#c2560a;--accent-soft:#fdebd9;--on-accent:#ffffff;--warn:#8a5200;--warn-soft:#fbf0d6;
--c-hospital:#b83a2e;--c-mosque:#c2560a;--c-school:#2b62a8;--c-park:#7b4bb7;
--f-ui:"IBM Plex Sans",system-ui,sans-serif;--f-head:"Newsreader",Georgia,serif;--f-mono:"IBM Plex Mono",ui-monospace,monospace;--f-ur:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;--r:12px}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#17110c;--surface:#201812;--ink:#f3ebe3;--ink2:#c4b4a6;--ink3:#9a8a7c;--line:#3a2d23;--accent:#ff9b4a;--accent-soft:#3a2410;--on-accent:#2a1300;--warn:#f0c36a;--warn-soft:#2b2410;--c-hospital:#ee7a6d;--c-mosque:#ff9b4a;--c-school:#7aa9ec;--c-park:#b99af0;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#17110c;--surface:#201812;--ink:#f3ebe3;--ink2:#c4b4a6;--ink3:#9a8a7c;--line:#3a2d23;--accent:#ff9b4a;--accent-soft:#3a2410;--on-accent:#2a1300;--warn:#f0c36a;--warn-soft:#2b2410;--c-hospital:#ee7a6d;--c-mosque:#ff9b4a;--c-school:#7aa9ec;--c-park:#b99af0;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:15px/1.55 var(--f-ui);margin:0;-webkit-text-size-adjust:100%}
.wrap{max-width:860px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px)) 56px;padding-right:max(16px,env(safe-area-inset-right,0px));text-align:center}
.top{display:flex;align-items:center;gap:10px;padding:18px 0;text-align:left;font:600 20px var(--f-head)}
.top svg{width:28px;height:28px;color:var(--accent)}
.hero{padding:26px 0 8px}
.eyebrow{font:500 11px var(--f-mono);letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
h1{font:600 clamp(32px,7vw,48px)/1.08 var(--f-head);margin:10px auto 12px;text-wrap:balance}
.lede{max-width:52ch;margin:0 auto 22px;color:var(--ink2);font-size:16.5px;text-wrap:balance}
form{display:flex;gap:10px;max-width:560px;margin:0 auto;flex-wrap:wrap}
form input{flex:1 1 260px;min-width:0;font:16px var(--f-ui);padding:14px 16px;border-radius:var(--r);border:1px solid var(--line);background:var(--surface);color:var(--ink);text-align:center}
form input:focus,button:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.btn{font:600 16px var(--f-ui);padding:14px 22px;border-radius:var(--r);border:0;background:var(--accent);color:var(--on-accent);cursor:pointer;flex:1 1 120px}
.btn:disabled{opacity:.6;cursor:default}
.hint{color:var(--ink3);font-size:13.5px;margin:12px auto 0;max-width:52ch}
.geth{font:600 24px var(--f-head);margin:34px 0 12px}
.gets{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.gc{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:14px;display:flex;flex-direction:column;align-items:center;gap:6px}
.gc svg{width:24px;height:24px;color:var(--accent)}
.gc b{font:600 15px var(--f-ui)}
.gc span{font-size:13px;color:var(--ink2)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:16px;margin-top:14px;text-align:center}
.card h2{font:600 20px var(--f-head);margin:0 0 4px}
.mono{font-family:var(--f-mono);font-size:13px}
.fine{color:var(--ink3);font-size:13px;margin:4px 0 0}
.row{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:10px}
.chip{font:500 13px var(--f-ui);padding:7px 12px;border-radius:99px;border:1px solid var(--line);background:var(--surface);color:var(--ink);text-decoration:none;cursor:pointer}
a.chip{color:var(--accent)}
.sum{background:var(--accent-soft);border-color:transparent;font-size:16px;line-height:1.6}
.sum .k{font:500 11px var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:var(--accent);display:block;margin-bottom:4px}
#map{height:340px;border-radius:var(--r);border:1px solid var(--line);margin-top:14px;z-index:0}
.cat h2{display:flex;gap:8px;align-items:center;justify-content:center}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block;background:var(--cc)}
.list{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:8px;text-align:left}
.pl{display:grid;grid-template-columns:30px 1fr auto;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--line);border-radius:10px}
.rank{width:26px;height:26px;border-radius:50%;background:var(--cc);color:#fff;font:600 13px var(--f-mono);display:grid;place-items:center}
.nm{font-weight:500;overflow-wrap:anywhere}
.nm a{color:inherit;text-decoration:none}.nm a:hover{text-decoration:underline}
.ur{font-family:var(--f-ur);font-size:14px;line-height:2;color:var(--ink2);display:block}
.ds{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ds b{font-weight:600}
.ds small{display:block;color:var(--ink3);font-size:12.5px}
.empty{color:var(--ink2);background:var(--warn-soft);border-radius:10px;padding:10px 12px;margin-top:12px;font-size:14px}
details.tr{text-align:left}
details.tr summary{cursor:pointer;font:600 16px var(--f-ui);text-align:center}
.st{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:8px}
.st li{border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:13.5px;overflow-wrap:anywhere}
.st .tn{font:500 13px var(--f-mono);color:var(--accent)}
.st .rs{display:block;color:var(--ink3);font:12.5px var(--f-mono);margin-top:2px}
.prog{text-align:center}
.prog ol{list-style:none;margin:14px auto 0;padding:0;max-width:560px;display:grid;gap:6px;text-align:left}
.prog li{font:13px var(--f-mono);color:var(--ink2);overflow-wrap:anywhere}
.prog li:last-child{color:var(--ink);font-weight:500}
.spin{width:22px;height:22px;border:3px solid var(--line);border-top-color:var(--accent);border-radius:50%;margin:0 auto 10px;animation:sp 1s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.spin{animation:none}}
.err{background:var(--warn-soft);border-color:transparent;color:var(--ink)}
footer{margin-top:26px;color:var(--ink3);font-size:12.5px;max-width:62ch;margin-left:auto;margin-right:auto}
@media (max-width:520px){.pl{grid-template-columns:28px 1fr}.ds{grid-column:2;text-align:left}}
</style>

<div class="wrap">
  <header class="top"><svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 25s8-6.6 8-13a8 8 0 1 0-16 0c0 6.4 8 13 8 13z"/><circle cx="14" cy="12" r="3"/></svg>NearbyPK</header>

  <section class="hero">
    <div class="eyebrow">Location agent · OpenStreetMap</div>
    <h1>Find What's Nearby</h1>
    <p class="lede">Give A Plus Code Or An Address. The Agent Finds The Nearest Hospitals, Mosques, Schools And Parks, With Real Road Distances.</p>
    <form id="sf" autocomplete="off">
      <input id="q" type="text" inputmode="text" placeholder="Type A Plus Code Or An Address..." aria-label="Plus Code or address" maxlength="200">
      <button class="btn" type="submit">Search</button>
    </form>
    <p class="hint">A short Plus Code needs a city or area name next to it. A full Plus Code works on its own.</p>
  </section>

  <section id="gets" aria-labelledby="gh">
    <h2 id="gh" class="geth">What you get from one search</h2>
    <div class="gets">
      <div class="gc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M5 7h14M5 12h14M5 17h9"/></svg><b>Nearest first</b><span>Hospitals, mosques, schools and parks, each in order of distance.</span></div>
      <div class="gc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19c4-1 3-7 8-7s4-6 8-7"/><circle cx="4" cy="19" r="1.6"/><circle cx="20" cy="5" r="1.6"/></svg><b>Real distances</b><span>Straight-line and road distance, with minutes by car.</span></div>
      <div class="gc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/></svg><b>Map</b><span>Every result on one map around your point.</span></div>
      <div class="gc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="6" r="2"/><circle cx="18" cy="12" r="2"/><circle cx="6" cy="18" r="2"/><path d="M8 6h5a3 3 0 0 1 3 3v1M8 18h5a3 3 0 0 0 3-3v-1"/></svg><b>Agent steps</b><span>See every tool the agent called and what came back.</span></div>
    </div>
  </section>

  <div id="prog" class="card prog" hidden></div>
  <div id="err" class="card err" hidden></div>

  <main id="res" hidden>
    <div class="card" id="origin"></div>
    <div class="card sum" id="summary" hidden></div>
    <div id="map" role="img" aria-label="Map of the results"></div>
    <div id="cats"></div>
    <details class="card tr" id="trace"></details>
  </main>

  <footer id="foot" hidden>Places come from OpenStreetMap contributors and can be missing or out of date. Road distances use the public OSRM demo server (driving) and are estimates to the nearest road point. Straight-line distance is as the crow flies. Not for emergency navigation.</footer>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<script>
(function(){
"use strict";
var $=function(i){return document.getElementById(i)};
var COL={hospital:"#b83a2e",mosque:"#c2560a",school:"#2b62a8",park:"#7b4bb7"};
var busy=false,map=null;
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function fmt(m){return m==null?"":m<1000?Math.round(m)+" m":(m/1000).toFixed(m<10000?2:1)+" km"}
function api(path,opt){return fetch(path,opt).then(function(r){return r.json().then(function(j){j._http=r.status;return j})})}
function setBusy(b){busy=b;var bt=document.querySelector("#sf button");bt.disabled=b;bt.textContent=b?"Searching…":"Search";$("q").disabled=b}
function showProg(log,elapsed){
  var p=$("prog");p.hidden=false;$("err").hidden=true;
  p.innerHTML='<div class="spin"></div><h2>The agent is working</h2><p class="fine">Usually 20 to 60 seconds. '+elapsed+' s so far.</p><ol>'+
    (log.length?log:["Starting"]).map(function(l){return "<li>"+esc(l)+"</li>"}).join("")+"</ol>";
}
function fail(msg){setBusy(false);$("prog").hidden=true;var e=$("err");e.hidden=false;e.innerHTML="<h2>The search did not finish</h2><p>"+esc(msg)+"</p>"}
function poll(id,bad){
  api("api/status?id="+encodeURIComponent(id)).then(function(s){
    if(s.state==="running"){showProg(s.log||[],s.elapsed||0);setTimeout(function(){poll(id,0)},1500)}
    else if(s.state==="done"){setBusy(false);$("prog").hidden=true;render(s.result);try{$("origin").scrollIntoView({block:"start"})}catch(e){}}
    else fail(s.error||"The run failed. Check the Colab cell output.")
  }).catch(function(){if(bad<5)setTimeout(function(){poll(id,bad+1)},3000);else fail("Lost contact with Colab. Make sure the Colab cell is still running, then reload this page.")});
}
function start(q){
  if(busy)return;setBusy(true);$("err").hidden=true;$("res").hidden=true;$("foot").hidden=true;if(map){try{map.remove()}catch(e){}map=null}showProg([],0);
  api("api/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query:q})}).then(function(j){
    if(!j.id){fail(j.error||"Could not start.");return}poll(j.id,0)
  }).catch(function(){fail("Cannot reach the Colab server. Make sure the Colab cell is still running.")});
}
$("sf").addEventListener("submit",function(e){e.preventDefault();var q=$("q").value.trim();if(q.length<3){$("q").focus();return}start(q)});

function render(r){
  $("res").hidden=false;$("foot").hidden=false;
  var o=r.origin,og=$("origin");
  if(!o){
    og.innerHTML="<h2>Could not place that</h2><p>"+esc(r.summary||"The agent could not find that location.")+"</p>";
    $("summary").hidden=true;$("map").hidden=true;$("cats").innerHTML="";renderTrace(r);return;
  }
  $("map").hidden=false;
  var coords=o.lat+", "+o.lon;
  og.innerHTML='<div class="eyebrow">Starting point</div><h2 dir="auto">'+esc(o.label)+'</h2><p class="mono">'+esc(coords)+'</p><p class="fine">Plus Code of this point: <span class="mono">'+esc(o.plus_code)+'</span></p><p class="fine">'+esc(o.method)+'</p>'+
    '<div class="row"><button type="button" class="chip" id="cp">Copy coordinates</button><a class="chip" target="_blank" rel="noopener noreferrer" href="https://www.openstreetmap.org/?mlat='+o.lat+'&amp;mlon='+o.lon+'#map=17/'+o.lat+'/'+o.lon+'">Open in OpenStreetMap</a></div>';
  $("cp").onclick=function(){var b=this;try{navigator.clipboard.writeText(coords).then(function(){b.textContent="Copied"},function(){b.textContent=coords})}catch(e){b.textContent=coords}};
  var s=$("summary");s.hidden=!r.summary;if(r.summary)s.innerHTML='<span class="k">Agent summary</span>'+esc(r.summary);
  $("cats").innerHTML=r.categories.map(cat).join("");
  renderTrace(r);drawMap(r);
}
function cat(c){
  var h='<section class="card cat" style="--cc:'+COL[c.key]+'"><h2><span class="dot"></span>'+esc(c.label)+(c.places.length?" · "+c.places.length+" nearest":"")+'</h2>';
  if(!c.searched)return h+'<div class="empty">The agent did not search this category.</div></section>';
  if(!c.found)return h+'<div class="empty">None found within '+fmt(c.radius_m)+'. OpenStreetMap may be incomplete here.</div></section>';
  h+='<p class="fine">'+c.found+' found within '+fmt(c.radius_m)+' · sorted by '+(c.sorted_by==="road"?"road distance":"straight-line distance")+'</p><ol class="list">';
  c.places.forEach(function(p,i){
    var main=c.sorted_by==="road"?fmt(p.road_m):fmt(p.straight_m);
    var sub=c.sorted_by==="road"?fmt(p.straight_m)+" straight"+(p.road_min?" · "+p.road_min+" min by car":""):"road distance not available";
    h+='<li class="pl"><span class="rank">'+(i+1)+'</span><div class="nm"><a href="'+esc(p.osm)+'" target="_blank" rel="noopener noreferrer" dir="auto">'+esc(p.name)+'</a>'+(p.name_ur&&p.name_ur!==p.name?'<span class="ur" dir="rtl">'+esc(p.name_ur)+'</span>':'')+'</div><div class="ds"><b>'+esc(main)+'</b><small>'+esc(sub)+'</small></div></li>';
  });
  return h+"</ol></section>";
}
function renderTrace(r){
  var t=$("trace"),n=(r.trace||[]).length;
  t.innerHTML='<summary>How the agent worked · '+n+' tool call'+(n===1?"":"s")+' in '+(r.steps||0)+' turn'+(r.steps===1?"":"s")+'</summary><ol class="st">'+
    (r.trace||[]).map(function(s){return '<li><span class="tn">'+esc(s.tool)+'('+esc(s.args)+')</span><span class="rs">'+esc(s.result)+'</span></li>'}).join("")+'</ol>'+(r.road_note?'<p class="fine">'+esc(r.road_note)+'</p>':'');
}
function drawMap(r){
  var o=r.origin;if(!window.L){$("map").hidden=true;return}
  try{
    if(map){map.remove();map=null}
    map=L.map("map",{scrollWheelZoom:false});
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:"&copy; OpenStreetMap contributors"}).addTo(map);
    var pts=[[o.lat,o.lon]];
    r.categories.forEach(function(c){c.places.forEach(function(p,i){
      pts.push([p.lat,p.lon]);
      L.circleMarker([p.lat,p.lon],{radius:7,color:"#fff",weight:2,fillColor:COL[c.key],fillOpacity:1}).addTo(map).bindTooltip(c.label+" "+(i+1)+": "+p.name);
    })});
    L.circleMarker([o.lat,o.lon],{radius:10,color:"#fff",weight:3,fillColor:"#111",fillOpacity:1}).addTo(map).bindTooltip("Your point");
    map.fitBounds(pts,{padding:[28,28],maxZoom:17});
    setTimeout(function(){map.invalidateSize()},150);
  }catch(e){$("map").hidden=true}
}
api("api/runs").then(function(l){if(Array.isArray(l)&&l.length)render(l[0])}).catch(function(){});
})();
</script>
'''
print('UI ready:', len(UI_HTML), 'characters')
