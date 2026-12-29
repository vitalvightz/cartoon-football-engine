import argparse, json
from pathlib import Path
from players import new
from league import advance, table, player_totals, fixtures, load_game, save_game, diagnostics_dir_for

def _summarize_match(m):
    return {
        'day': m.get('day'),
        'home': m['home'],
        'away': m['away'],
        'score': m['score'],
        'events': len(m.get('events', ())),
    }


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=['next','table','reset','season','stats']); ap.add_argument('--save',default='cartoon_save_expanded.json'); ap.add_argument('--full',action='store_true',help='print full match reports on next'); args=ap.parse_args(); path=Path(args.save); s=load_game(path) if path.exists() and args.command!='reset' else new()
    diag_dir=diagnostics_dir_for(path)
    if args.command=='stats': print(json.dumps(player_totals(s),indent=2))
    if args.command=='next':
        ms=advance(s, diagnostics_dir=diag_dir)
        print(json.dumps(ms if args.full else [_summarize_match(m) for m in ms],indent=2))
    if args.command=='season':
        while s['day']<len(fixtures()):
            advance(s, diagnostics_dir=diag_dir)
            save_game(path, s, diagnostics_dir=diag_dir)    # a season takes hours: stopping loses one round at most
    print(json.dumps(table(s),indent=2))
    if args.command in ('next','reset') or not path.exists():
        save_game(path, s, diagnostics_dir=diag_dir)

if __name__=='__main__':
    main()
