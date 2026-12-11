"""Butler alerts launcher (the .exe is built from this file).
No arguments: asks for sport, team, then live or replay.
  butler.py mlb [mlb_alerts flags]   e.g. butler.py mlb --team 112 --live
  butler.py nfl [nfl_alerts flags]   e.g. butler.py nfl --team DET --replay
  butler.py [nfl_alerts flags]       same as nfl_alerts.py (kept for old usage)
Read-only. Nothing is written to disk; only public score feeds are read."""
import sys

import mlb_alerts
import nfl_alerts


def ask(prompt):
    return input(prompt).strip()


def pick_number(prompt, count):
    while True:
        s = ask(prompt)
        if s.isdigit() and 1 <= int(s) <= count:
            return int(s)
        print(f"Pick a number from 1 to {count}.")


def pick_sport():
    print("1) Baseball (MLB)")
    print("2) Football (NFL)")
    return "mlb" if pick_number("Sport number: ", 2) == 1 else "nfl"


def pick_team(sport):
    if sport == "mlb":
        teams = mlb_alerts.MLB_TEAMS
        for i, (team_id, name) in enumerate(teams, 1):
            print(f"{i:2}. {name} (teamId {team_id})")
        return teams[pick_number("Team number: ", len(teams)) - 1][0]
    teams = nfl_alerts.TEAMS
    for i, (abbr, name) in enumerate(teams, 1):
        print(f"{i:2}. {name} ({abbr})")
    return teams[pick_number("Team number: ", len(teams)) - 1][0]


def pick_mode():
    print("1) Live (follow the game now)")
    print("2) Replay (most recent finished game)")
    return "live" if pick_number("Live or replay number: ", 2) == 1 else "replay"


def run_mlb(team, mode):
    if mode == "live":
        pk = mlb_alerts.todays_game(team)
        if not pk:
            print("No MLB game today for that team (offseason or off day).")
            return
        print("Following today's game. Press Ctrl+C to stop.")
        mlb_alerts.live(pk)
        return
    pk = mlb_alerts.latest_final_game(team)
    if not pk:
        print(f"No Final game for that team in the last {mlb_alerts.LOOKBACK_DAYS} days.")
        return
    mlb_alerts.replay(pk)


def run_nfl(team, mode):
    if mode == "live":
        print("Following this week's games for that team. Press Ctrl+C to stop.")
        nfl_alerts.live(team, 30)
        return
    if not nfl_alerts.print_replay(team):
        return


def interactive():
    try:
        sport = pick_sport()
        team = pick_team(sport)
        mode = pick_mode()
        replay = mode == "replay"
        try:
            if sport == "mlb":
                run_mlb(team, mode)
            else:
                run_nfl(team, mode)
        except OSError as e:  # network errors from urllib are OSError subclasses
            print(f"Could not reach the score feed: {e}")
        if replay:
            input("\nPress Enter to close...")
    except (EOFError, KeyboardInterrupt):
        print("\nBye.")


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if not args:
        return interactive()
    if args[0] == "mlb":
        return mlb_alerts.main(args[1:])
    if args[0] == "nfl":
        return nfl_alerts.main(args[1:])
    return nfl_alerts.main(args)


if __name__ == "__main__":
    main()
