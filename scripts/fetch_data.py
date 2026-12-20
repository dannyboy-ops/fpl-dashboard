import json
import pathlib
import time
from datetime import datetime, timezone

import requests

BASE = "https://fantasy.premierleague.com/api"
OUT = pathlib.Path("data")
OUT.mkdir(exist_ok=True)


def get(path):
    r = requests.get(
        f"{BASE}/{path}",
        headers={"User-Agent": "fpl-dashboard"},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()


def save(name, data):
    (OUT / name).write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")


boot = get("bootstrap-static/")
save("players.json", boot["elements"])
save("teams.json", boot["teams"])
save("gameweeks.json", boot["events"])
save("fixtures.json", get("fixtures/"))

# Points and minutes for every player in every finished gameweek:
# {gameweek: {player_id: [points, minutes]}}
history = {}
for ev in boot["events"]:
    if ev["finished"]:
        live = get(f"event/{ev['id']}/live/")
        history[ev["id"]] = {
            e["id"]: [e["stats"]["total_points"], e["stats"]["minutes"]]
            for e in live["elements"]
        }
        time.sleep(0.3)  # be polite to the API
save("history.json", history)

save("meta.json", {"updated": datetime.now(timezone.utc).isoformat()})

print(f"Saved {len(boot['elements'])} players and {len(history)} gameweeks of history")