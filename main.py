import argparse, json
from pathlib import Path
from players import new
from league import advance, table, player_totals, fixtures

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=['next','table','reset','season','stats','analytics']); ap.add_argument('--save',default='cartoon_save_expanded.json'); args=ap.parse_args(); path=Path(args.save); s=json.loads(path.read_text()) if path.exists() and args.command!='reset' else new()
    if args.command=='analytics':
        from stats.analytics import season_totals
        print(json.dumps(season_totals(s['history']),indent=2)); return
    if args.command=='stats': print(json.dumps(player_totals(s),indent=2))
    if args.command=='next': print(json.dumps(advance(s),indent=2))
    if args.command=='season':
        while s['day']<len(fixtures()): advance(s)
    print(json.dumps(table(s),indent=2)); path.write_text(json.dumps(s,indent=2))

if __name__=='__main__':
    main()

