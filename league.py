import gzip
import json
import os
import random
import re
import tempfile
from collections import Counter
from copy import deepcopy
from pathlib import Path
from players import ROSTERS, FIRST

EVENT_DIAGNOSTIC_COLLECTIONS = ('pass_events', 'shot_events', 'dribble_events', 'tackle_events')

def _slug(text):
    return re.sub(r'[^a-z0-9]+', '_', str(text).lower()).strip('_') or 'item'

def diagnostics_filename(report):
    day = int(report.get('day', 0))
    return f"{day:02d}_{_slug(report.get('home'))}_vs_{_slug(report.get('away'))}.json.gz"

def diagnostics_dir_for(save_path):
    path = Path(save_path)
    return path.with_name(f"{path.stem}.diagnostics")

def _collect_diagnostics(report):
    """Collect heavy contact_shadow blobs from report events without mutating report."""
    diagnostics = {}
    for key in EVENT_DIAGNOSTIC_COLLECTIONS:
        entries = {}
        for i, event in enumerate(report.get(key, ())):
            if 'contact_shadow' in event:
                entries[str(i)] = event['contact_shadow']
        if entries:
            diagnostics[key] = entries
    return diagnostics

def extract_diagnostics(report):
    """Pop heavy contact_shadow blobs from report events into a separate dict."""
    diagnostics = _collect_diagnostics(report)
    for key, entries in diagnostics.items():
        events = report[key]
        for index_str in entries:
            del events[int(index_str)]['contact_shadow']
    return diagnostics

def attach_diagnostics(report, diagnostics):
    """Return a copy of report with previously extracted contact_shadow blobs restored."""
    if report.get('diagnostics_ref') and not diagnostics:
        raise ValueError(f"Missing diagnostics payload for sidecar {report['diagnostics_ref']}")
    restored = deepcopy(report)
    for key, entries in (diagnostics or {}).items():
        if key not in restored:
            raise KeyError(f"Missing event collection {key!r} while restoring diagnostics")
        events = restored[key]
        for index_str, payload in entries.items():
            index = int(index_str)
            if not (0 <= index < len(events)):
                raise IndexError(f"Diagnostic index {index} out of range for {key!r} (len={len(events)})")
            events[index]['contact_shadow'] = deepcopy(payload)
    return restored

def _atomic_write_text(target, text):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=target.name + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            fh.write(text)
        os.replace(tmp_name, target)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise

def save_diagnostics(diagnostics_dir, report, diagnostics):
    directory = Path(diagnostics_dir)
    directory.mkdir(parents=True, exist_ok=True)
    name = diagnostics_filename(report)
    target = directory / name
    fd, tmp_name = tempfile.mkstemp(dir=directory, prefix=name + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as raw:
            with gzip.GzipFile(fileobj=raw, mode='wb') as gz:
                gz.write(json.dumps(diagnostics, separators=(',', ':')).encode('utf-8'))
        os.replace(tmp_name, target)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return f"{directory.name}/{name}"

def load_diagnostics(save_path, report):
    """Load a match's gzipped contact_shadow sidecar on demand."""
    ref = report.get('diagnostics_ref')
    if not ref:
        return {}
    path = Path(save_path).parent / ref
    if not path.is_file():
        raise FileNotFoundError(f"Missing diagnostics sidecar: {path}")
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        return json.load(fh)

def compact_report(report, diagnostics_dir=None):
    """Deduplicate action_events and optionally offload contact_shadow to a gzip sidecar."""
    if 'action_events' in report and any(k in report for k in ('pass_events', 'dribble_events', 'shot_events')):
        del report['action_events']
    if diagnostics_dir is not None:
        diagnostics = _collect_diagnostics(report)
        if diagnostics:
            # Persist sidecar first so a write failure never discards inline contact_shadow.
            ref = save_diagnostics(diagnostics_dir, report, diagnostics)
            extract_diagnostics(report)
            report['diagnostics_ref'] = ref
    return report

def load_game(path):
    """Load a compact or legacy save file."""
    return json.loads(Path(path).read_text(encoding='utf-8'))

def save_game(path, s, *, diagnostics_dir=None):
    """Persist a save file as compact JSON, migrating legacy history reports losslessly."""
    target = Path(path)
    diag_dir = diagnostics_dir_for(target) if diagnostics_dir is None else Path(diagnostics_dir)
    for report in s.get('history', ()):
        compact_report(report, diag_dir)
        ref = report.get('diagnostics_ref')
        if ref and not (target.parent / ref).is_file():
            raise FileNotFoundError(f"Missing diagnostics sidecar: {target.parent / ref}")
    _atomic_write_text(target, json.dumps(s, separators=(',', ':')))

def fixtures():
    # Circle rotation, with the established first round fixed.
    pairs=[(x[0],x[1]) for x in FIRST]
    extra=[t for t in ROSTERS if all(t not in pair for pair in pairs)]
    pairs+=list(zip(extra[::2],extra[1::2]))
    a=[x[0] for x in pairs]+[x[1] for x in pairs][::-1]; rounds=[]
    for i in range(len(a)-1):
        rounds.append([(a[j],a[-1-j]) if (i+j)%2==0 or i==0 else (a[-1-j],a[j]) for j in range(len(a)//2)])
        a=[a[0],a[-1],*a[1:-1]]
    return rounds+[[(b,a) for a,b in r] for r in rounds]
def table(s):
    t={k:dict(club=k,P=0,W=0,D=0,L=0,GF=0,GA=0,GD=0,Pts=0) for k in ROSTERS}
    for m in s['history']:
        for i,k in enumerate([m['home'],m['away']]):
            x,y=m['score'][i],m['score'][1-i]; z=t[k]; z['P']+=1; z['GF']+=x; z['GA']+=y; z['GD']+=x-y; z['W']+=x>y; z['D']+=x==y; z['L']+=x<y; z['Pts']+=3 if x>y else int(x==y)
    return sorted(t.values(),key=lambda z:(-z['Pts'],-z['GD'],-z['GF'],z['club']))
def player_totals(s):
    totals={k:Counter() for k in s['players']}
    for m in s['history']:
        for k,st in m.get('stats',{}).items():
            if k in totals: totals[k].update(st)
    return {k:dict(v, historical_goals=s['players'][k]['goals'], historical_apps=s['players'][k]['apps']) for k,v in totals.items()}
def advance(s, *, diagnostics_dir=None):
    from engine import match
    if s['day']>=len(fixtures()): return []
    r=random.Random(s['seed']+s['day']); pending=[(h,a) for h,a in fixtures()[0] if not any(m['day']==1 and m['home']==h and m['away']==a for m in s['history'])] if s['day']==1 else []
    def play_and_store(h, a, day=None):
        report = match(s, h, a, r)
        if day is not None:
            report['day'] = day
        if diagnostics_dir is not None:
            compact_report(report, diagnostics_dir)
        return report
    if pending:
        ms=[play_and_store(h,a,day=1) for h,a in pending]
        s['history']+=ms
        return ms
    ms=[play_and_store(h,a) for h,a in fixtures()[s['day']]]; s['history']+=ms; s['day']+=1; return ms
