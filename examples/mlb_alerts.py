"""Baseball play-by-play alerts. Read-only, local. Uses MLB's unofficial Stats API (no key).
Usage: python mlb_alerts.py --game 824705 --replay   (replay prints a finished game's scoring plays)
       python mlb_alerts.py --team 112 --replay      (replay the team's most recent Final game, last 10 days)
       python mlb_alerts.py --team 112 --live        (poll today's game for a team)
Importable: from mlb_alerts import MLB_TEAMS, latest_final_game, scoring_lines, live, replay
Only prints alerts; the butler decides where to push them."""
import argparse, datetime, gzip, json, time, urllib.request

B = "https://statsapi.mlb.com/api/v1"
LOOKBACK_DAYS = 10
# 2026 regular season ended in early October. In the offseason, replay looks back from here instead of today.
SEASON_END = datetime.date(2026, 10, 5)

# (teamId, name) for all 30 MLB clubs
MLB_TEAMS = [
    (108, "Los Angeles Angels"), (109, "Arizona Diamondbacks"), (110, "Baltimore Orioles"),
    (111, "Boston Red Sox"), (112, "Chicago Cubs"), (113, "Cincinnati Reds"),
    (114, "Cleveland Guardians"), (115, "Colorado Rockies"), (116, "Detroit Tigers"),
    (117, "Houston Astros"), (118, "Kansas City Royals"), (119, "Los Angeles Dodgers"),
    (120, "Washington Nationals"), (121, "New York Mets"), (133, "Athletics"),
    (134, "Pittsburgh Pirates"), (135, "San Diego Padres"), (136, "Seattle Mariners"),
    (137, "San Francisco Giants"), (138, "St. Louis Cardinals"), (139, "Tampa Bay Rays"),
    (140, "Texas Rangers"), (141, "Toronto Blue Jays"), (142, "Minnesota Twins"),
    (143, "Philadelphia Phillies"), (144, "Atlanta Braves"), (145, "Chicago White Sox"),
    (146, "Miami Marlins"), (147, "New York Yankees"), (158, "Milwaukee Brewers"),
]


def get(u):
    with urllib.request.urlopen(u, timeout=20) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return json.loads(raw)


def plays(pk):
    return get(f"{B}/game/{pk}/playByPlay")["allPlays"]


def alert(p):
    r = p["result"]; a = p["about"]
    if not a.get("isScoringPlay"):
        return None
    half = "top" if a["isTopInning"] else "bot"
    return f"{half} {a['inning']}: {r['description']}  [{r.get('awayScore')}-{r.get('homeScore')}]"


def scoring_lines(pk, only_complete=True):
    """Printable scoring-play lines for a game, in game order."""
    out = []
    for p in plays(pk):
        if only_complete and not p["about"].get("isComplete"):
            continue
        m = alert(p)
        if m:
            out.append(m)
    return out


def todays_game(team, day=None):
    d = (day or datetime.date.today()).isoformat()
    s = get(f"{B}/schedule?sportId=1&date={d}&teamId={team}")
    g = [x for dt in s.get("dates", []) for x in dt["games"]]
    return g[0]["gamePk"] if g else None


def latest_final_game(team, today=None, lookback=LOOKBACK_DAYS):
    """gamePk of the team's most recent Final game in the last `lookback` days, or None."""
    end = today or min(datetime.date.today(), SEASON_END)
    start = end - datetime.timedelta(days=lookback)
    s = get(f"{B}/schedule?sportId=1&gameType=R&teamId={team}"
            f"&startDate={start.isoformat()}&endDate={end.isoformat()}")
    finals = [g for dt in s.get("dates", []) for g in dt["games"]
              if g.get("status", {}).get("abstractGameState") == "Final"]
    if not finals:
        return None
    finals.sort(key=lambda g: g.get("gameDate", ""))
    return finals[-1]["gamePk"]


def replay(pk):
    """Print a finished game's scoring plays. Returns False if there is nothing to print."""
    lines = scoring_lines(pk)
    if not lines:
        print(f"No scoring plays found for game {pk}.")
        return False
    print(f"REPLAY game {pk}")
    for m in lines:
        print(m)
    return True


def live(pk, every=20):
    seen = 0
    try:
        while True:
            ps = plays(pk)
            for p in ps[seen:]:
                if p["about"].get("isComplete"):
                    m = alert(p)
                    if m:
                        print(m, flush=True)
            seen = len(ps)
            time.sleep(every)
    except KeyboardInterrupt:
        print("Stopped.")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=int)
    ap.add_argument("--team", type=int)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--every", type=int, default=20)
    a = ap.parse_args(argv)
    if a.replay:
        if a.game:
            pk = a.game
        elif a.team:
            pk = latest_final_game(a.team)
            if not pk:
                print(f"No Final game for team {a.team} in the last {LOOKBACK_DAYS} days.")
                return False
        else:
            ap.error("--replay needs --game or --team")
        return replay(pk)
    pk = a.game or (todays_game(a.team) if a.team else None)
    if not pk:
        print("No game today for that team (offseason or off day).")
        return False
    if a.live:
        live(pk, a.every)
    else:
        for m in scoring_lines(pk):
            print(m)
    return True


if __name__ == "__main__":
    main()
