import json
import pathlib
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
    (OUT / name).write_text(json.dumps(data), encoding="utf-8")


bootstrap = get("bootstrap-static/")
save("players.json", bootstrap["elements"])      # every player and their season stats
save("teams.json", bootstrap["teams"])           # clubs
save("gameweeks.json", bootstrap["events"])      # gameweek info and deadlines
save("fixtures.json", get("fixtures/"))          # all fixtures with difficulty ratings

print(f"Saved {len(bootstrap['elements'])} players")