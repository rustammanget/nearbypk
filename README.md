# NearbyPK

**Give a Plus Code or an address. Get the nearest hospitals, mosques, schools and parks, with real road distances.**

NearbyPK is a small tool-calling agent built with [LangGraph](https://github.com/langchain-ai/langgraph) and Gemini. The model decides which tool to call next and when to stop. The page shows the results, a map, and every tool call the agent made.

- **Nearest first:** four categories, each sorted by distance.
- **Real distances:** straight-line distance and road distance with minutes by car.
- **Map:** every result around your point.
- **Agent steps:** a trace of each tool call and what came back.

It accepts a full Google Plus Code (`8FVC9G8F+6W`), a short Plus Code with a city (`8J2F+QX Lahore`), or an ordinary address.

## How it works

```mermaid
flowchart LR
  U[User input] --> A{Agent<br/>Gemini}
  A -->|calls| L[locate<br/>Plus Code or address to lat/lon]
  A -->|calls| F[find_places<br/>OpenStreetMap Overpass]
  A -->|calls| R[get_road_distances<br/>OSRM]
  L --> A
  F --> A
  R --> A
  A -->|done| P[Python builds the result<br/>sorted lists + map + trace]
```

The loop is a LangGraph `StateGraph` with two nodes, `agent` and `tools`, and one conditional edge: if the model asked for tools, run them and go back to the model, otherwise finish.

| Tool | What it does | Data source |
|---|---|---|
| `locate` | Decodes a Plus Code in plain Python, completes a short code using the location of the city, or searches an address | Open Location Code algorithm, OpenStreetMap Nominatim |
| `find_places` | Finds hospitals, mosques, schools or parks around the point and returns the nearest by straight-line distance | OpenStreetMap via Overpass |
| `get_road_distances` | Adds road distance and minutes by car for the nearest candidates | OSRM public demo server |

**What the model does:** chooses the order of tool calls, widens the search radius (1, 2, 5, then 10 km) when a category returns fewer than 3 places, handles an error, and writes a short summary.

**What Python does:** every number, the Plus Code decoding, distance calculation, de-duplication and sorting. The model never writes a distance.

**Guard rails:** at most 14 agent turns and 12 searches per run, search radius capped at 10 km, tool errors are returned to the agent as text so it can recover, and only one search runs at a time.

## Run it in Google Colab

1. Open `NearbyPK.ipynb` in Colab.
2. In Colab, open the key icon (Secrets) and add your Gemini key as `GOOGLE_API_KEY` (`GEMINI_API_KEY` also works). Turn on notebook access.
3. Run the three cells in order. If cell 1 asks you to restart the session, do it and run the cells again.
4. Cell 3 prints a link. Open it in the browser where you are signed in to Google.

You need a free [Gemini API key](https://aistudio.google.com/apikey). No other key or card is needed.

## Files

| File | What it is |
|---|---|
| `nearby_agent.py` | The agent, the tools, the Plus Code code and the Flask server |
| `nearby_ui.html` | The web page: HTML, CSS and JavaScript in one file |
| `NearbyPK.ipynb` | The three Colab cells that run everything |
| `requirements.txt` | Python packages |

## Known limits

- **OpenStreetMap is incomplete in places.** Some mosques and schools in Pakistan are missing or unnamed, so a place that is not on the map will not be found.
- **Road distance is an estimate.** It uses the free public OSRM demo server (driving only), which can be slow or unavailable. If it fails, the page shows straight-line distance and says so. The distance goes to the nearest road point, not the door.
- **Only the nearest six per category (by straight line) get a road distance.** In rare cases the true nearest by road could be seventh or further.
- **A short Plus Code needs a city.** It is completed using the location of the city name, so a wrong or very broad name can place it in the wrong area.
- **Tool calling depends on the model.** The agent can occasionally skip a step. The step limit and the trace make this visible.
- **There are no automated tests yet.** The Plus Code functions were checked by hand against the official example codes. Unit tests for them are the next step.
- It is a prototype. It runs inside a Colab session for one user at a time. Not for emergency navigation.

## Data and credits

Place data © OpenStreetMap contributors (ODbL). Address search by Nominatim, search by Overpass API, routing by the OSRM demo server. Please respect their usage policies if you run this a lot.

## License

MIT. See `LICENSE`.
