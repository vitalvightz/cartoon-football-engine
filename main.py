import argparse, json
from pathlib import Path
from players import new
from league import advance, table, player_totals, fixtures

def _summarize_match(m):
    return {
        'day': m.get('day'),
        'home': m['home'],
        'away': m['away'],
        'score': m['score'],
        'events': len(m.get('events', ())),
    }


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=['next','table','reset','season','stats']); ap.add_argument('--save',default='cartoon_save_expanded.json'); ap.add_argument('--full',action='store_true',help='print full match reports on next'); args=ap.parse_args(); path=Path(args.save); s=json.loads(path.read_text()) if path.exists() and args.command!='reset' else new()
    if args.command=='stats': print(json.dumps(player_totals(s),indent=2))
    if args.command=='next':
        ms=advance(s)
        print(json.dumps(ms if args.full else [_summarize_match(m) for m in ms],indent=2))
    if args.command=='season':
        while s['day']<len(fixtures()): advance(s)
    print(json.dumps(table(s),indent=2)); path.write_text(json.dumps(s,indent=2))

if __name__=='__main__':
    main()
