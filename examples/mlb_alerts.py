"""Baseball play-by-play alert prototype. Read-only, local. Uses MLB's unofficial Stats API.
Usage: python mlb_alerts.py --game 824705 [--replay]   (replay prints a finished game's scoring plays)
       python mlb_alerts.py --team 112 --live          (poll today's game for a team)
Only prints alerts; the butler decides where to push them."""
import argparse, json, time, urllib.request, datetime
B = "https://statsapi.mlb.com/api/v1"
def get(u):
    with urllib.request.urlopen(u, timeout=20) as r: return json.load(r)
def plays(pk): return get(f"{B}/game/{pk}/playByPlay")["allPlays"]
def alert(p):
    r = p["result"]; a = p["about"]
    if not a.get("isScoringPlay"): return None
    half = "top" if a["isTopInning"] else "bot"
    return f"{half} {a['inning']}: {r['description']}  [{r.get('awayScore')}-{r.get('homeScore')}]"
def todays_game(team):
    d = datetime.date.today().isoformat()
    s = get(f"{B}/schedule?sportId=1&date={d}&teamId={team}")
    g = [x for dt in s["dates"] for x in dt["games"]]
    return g[0]["gamePk"] if g else None
ap = argparse.ArgumentParser()
ap.add_argument("--game", type=int); ap.add_argument("--team", type=int)
ap.add_argument("--live", action="store_true"); ap.add_argument("--replay", action="store_true")
a = ap.parse_args()
pk = a.game or (todays_game(a.team) if a.team else None)
if not pk: raise SystemExit("No game today for that team (offseason or off day).")
seen = 0
while True:
    ps = plays(pk)
    for p in ps[seen:]:
        if p["about"].get("isComplete"):
            m = alert(p)
            if m: print(m, flush=True)
    seen = len(ps)
    if a.replay or not a.live: break
    time.sleep(20)
