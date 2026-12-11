"""Read-only NFL score alerts. Uses ESPN's public scoreboard and summary feeds (unofficial, no key).
Usage:
  python nfl_alerts.py                        # menu: pick a team, then live or replay
  python nfl_alerts.py --list                 # this week's games (add --team for one team)
  python nfl_alerts.py --team DET --live      # poll and print alerts when a game moves
  python nfl_alerts.py --team DET --replay    # newest finished 2026 game: scoring plays + final
  python nfl_alerts.py --live                 # every game this week
Nothing is written to disk and nothing is sent anywhere but this terminal.
Importable: from nfl_alerts import TEAMS, latest_final, scoring_plays, diff, snap"""
import argparse, datetime, gzip, json, sys, time, urllib.request

BASE = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"
SEASON_FIRST_DAY = datetime.date(2026, 8, 1)  # 2026 preseason starts early August; older games don't count

TEAMS = [
    ("ARI", "Arizona Cardinals"), ("ATL", "Atlanta Falcons"), ("BAL", "Baltimore Ravens"),
    ("BUF", "Buffalo Bills"), ("CAR", "Carolina Panthers"), ("CHI", "Chicago Bears"),
    ("CIN", "Cincinnati Bengals"), ("CLE", "Cleveland Browns"), ("DAL", "Dallas Cowboys"),
    ("DEN", "Denver Broncos"), ("DET", "Detroit Lions"), ("GB", "Green Bay Packers"),
    ("HOU", "Houston Texans"), ("IND", "Indianapolis Colts"), ("JAX", "Jacksonville Jaguars"),
    ("KC", "Kansas City Chiefs"), ("LV", "Las Vegas Raiders"), ("LAC", "Los Angeles Chargers"),
    ("LAR", "Los Angeles Rams"), ("MIA", "Miami Dolphins"), ("MIN", "Minnesota Vikings"),
    ("NE", "New England Patriots"), ("NO", "New Orleans Saints"), ("NYG", "New York Giants"),
    ("NYJ", "New York Jets"), ("PHI", "Philadelphia Eagles"), ("PIT", "Pittsburgh Steelers"),
    ("SF", "San Francisco 49ers"), ("SEA", "Seattle Seahawks"), ("TB", "Tampa Bay Buccaneers"),
    ("TEN", "Tennessee Titans"), ("WSH", "Washington Commanders"),
]


def get(u):
    with urllib.request.urlopen(u, timeout=20) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return json.loads(raw)


def snap(e):
    c = e["competitions"][0]
    t = {x["homeAway"]: x for x in c["competitors"]}
    return {
        "id": e["id"], "name": e["shortName"], "day": e["date"][:10],
        "state": e["status"]["type"]["state"],  # pre / in / post
        "clock": e["status"]["type"]["shortDetail"],
        "away": t["away"]["team"]["abbreviation"], "as": int(t["away"]["score"] or 0),
        "home": t["home"]["team"]["abbreviation"], "hs": int(t["home"]["score"] or 0),
    }


def line(s):
    return f'{s["away"]} {s["as"]} - {s["home"]} {s["hs"]}  ({s["clock"]})'


def diff(old, new):
    """Return an alert string if something worth saying changed, else None."""
    if old is None:
        return None
    if old["state"] == "pre" and new["state"] == "in":
        return f'KICKOFF: {line(new)}'
    if old["state"] != "post" and new["state"] == "post":
        return f'FINAL: {line(new)}'
    da, dh = new["as"] - old["as"], new["hs"] - old["hs"]
    if da or dh:
        who, pts = (new["away"], da) if da else (new["home"], dh)
        kind = {6: "TOUCHDOWN", 7: "TOUCHDOWN (+PAT)", 8: "TOUCHDOWN (+2)", 3: "FIELD GOAL", 2: "SAFETY"}.get(pts, f"+{pts}")
        return f'{kind} {who}: {line(new)}'
    return None


def games_on(day=None):
    """Snapshots for one day (YYYYMMDD via the scoreboard dates= parameter), or the current week if day is None."""
    u = f"{BASE}/scoreboard" + (f"?dates={day}" if day else "")
    return [snap(e) for e in get(u).get("events", [])]


def team_filter(games, team):
    return [g for g in games if not team or team in (g["away"], g["home"])]


def latest_final(team, today=None):
    """Newest finished 2026 game for team. Scans scoreboard days backwards, one request per day."""
    day = today or datetime.date.today()
    while day >= SEASON_FIRST_DAY:
        for g in team_filter(games_on(day.strftime("%Y%m%d")), team):
            if g["state"] == "post":
                return g
        day -= datetime.timedelta(days=1)
    return None


def scoring_plays(event_id):
    """Scoring plays from the game summary, one printable line each, in game order."""
    out = []
    for p in get(f"{BASE}/summary?event={event_id}").get("scoringPlays", []):
        n = p.get("period", {}).get("number", 0)
        q = f"Q{n}" if n <= 4 else "OT"
        team = p.get("team", {}).get("abbreviation", "")
        score = f'{p.get("awayScore", "?")}-{p.get("homeScore", "?")}'
        out.append(f'{q} {p.get("clock", {}).get("displayValue", "")}  {team}: {p.get("text", "").strip()}  [{score}]')
    return out


def print_replay(team):
    g = latest_final(team)
    if g is None:
        print(f"No finished 2026 game found for {team} since {SEASON_FIRST_DAY}.")
        return False
    print(f'REPLAY {g["name"]}  ({g["day"]})')
    for p in scoring_plays(g["id"]):
        print(p)
    print(f"FINAL: {line(g)}")
    return True


def live(team, every):
    last = {}
    try:
        while True:
            for g in team_filter(games_on(), team):
                if g["id"] not in last and g["state"] != "pre":
                    print(time.strftime("%H:%M:%S"), "NOW:", line(g), flush=True)
                msg = diff(last.get(g["id"]), g)
                if msg:
                    print(time.strftime("%H:%M:%S"), msg, flush=True)
                last[g["id"]] = g
            time.sleep(every)
    except KeyboardInterrupt:
        print("Stopped.")


def pick_team():
    for i, (abbr, name) in enumerate(TEAMS, 1):
        print(f"{i:2}. {name} ({abbr})")
    while True:
        s = input("Team number: ").strip()
        if s.isdigit() and 1 <= int(s) <= len(TEAMS):
            return TEAMS[int(s) - 1][0]
        print("Pick a number from 1 to 32.")


def menu(every):
    team = pick_team()
    choice = input("1) Live  2) Replay newest final: ").strip()
    if choice == "2":
        print_replay(team)
    else:
        live(team, every)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    args = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", type=str.upper); ap.add_argument("--live", action="store_true")
    ap.add_argument("--list", action="store_true"); ap.add_argument("--replay", action="store_true")
    ap.add_argument("--every", type=int, default=30)
    a = ap.parse_args(args)
    if not args:
        try:
            return menu(a.every)
        except (EOFError, KeyboardInterrupt):
            print("Bye.")
            return
    if a.team and a.team not in {abbr for abbr, _ in TEAMS}:
        ap.error(f"unknown team {a.team}; run with --list to see games, menu lists all 32")
    if a.replay:
        if not a.team:
            ap.error("--replay needs --team")
        if not print_replay(a.team):
            raise SystemExit(1)
    elif a.live:
        live(a.team, a.every)
    else:
        for g in team_filter(games_on(), a.team):
            print(line(g), "|", g["state"])


if __name__ == "__main__":
    main()
