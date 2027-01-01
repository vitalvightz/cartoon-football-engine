"""Make a silent MP4 from native practice frames and optional German learning tracks."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
import numpy as np

from build_up import CASES, FULL_BACK, lab, run


def practice_clips():
    for title, winger_y, holder, back_y in CASES:
        (frames, thoughts, events, _), _ = run(winger_y, holder, back_y)
        yield practice_clip(title, (frames, thoughts, events))


def practice_clip(title, recording, *, both=False):
    frames, thoughts, events = recording[:3]
    home = np.array([list(f.x[:11]) for f in frames]), np.array([list(f.y[:11]) for f in frames])
    away = np.array([list(f.x[11:]) for f in frames]), np.array([list(f.y[11:]) for f in frames])
    ball = np.array([(f.bx, f.by, f.bz) for f in frames])
    slots = (FULL_BACK, 2) if both else (FULL_BACK,)
    decisions = [t for t in thoughts if t.who in slots]
    return title, np.stack(home,-1), np.stack(away,-1), ball, FULL_BACK, decisions, events, 10


def german_spells(folder):
    from practice import replay

    folder = folder.resolve()
    files = list(folder.glob('*.npz'))
    if folder.name != 'german' or {'reserved','spare'}.intersection(folder.parts) or len(files) != 7 or any(
            not path.name.startswith('DFL-MAT-') or path.is_symlink() for path in files):
        raise ValueError('Use only the seven converted German learning matches.')
    return replay.spells(folder, least=6, most=14)


def professional_clips(folder):
    found = set()
    for spell, (ours, theirs, ball, holders, _) in enumerate(german_spells(folder)):
        for start in range(0,len(ball)-20,5):
            end = start+21
            if holders[start] not in (2,3) or not 10 <= ball[start,0] <= 35:
                continue
            fb = 1 if ball[start,1]>34 else 4
            sign = 1 if fb == 1 else -1
            wide = sign*(ours[start,fb,1]-34)
            if not 9 <= wide <= 29 or np.linalg.norm(ours[start,fb]-ball[start,:2]) > 26:
                continue
            # Separate an outward offer that receives from an existing outlet that holds.
            dy = sign*(ours[end-1,fb,1]-ours[start,fb,1])
            receive = fb in holders[start:end]
            travelled = np.max(np.linalg.norm(ours[start:end,fb]-ours[start,fb],axis=1))
            if dy >= 2 and receive:
                label = 'Widens and receives'
            elif travelled <= 2 and not receive and wide >= 17:
                label = 'Holds a wide position'
            else:
                continue
            if label in found:
                continue
            found.add(label)
            print(f'{label} | spell {spell}, sample {start}, slot {fb}, outward {dy:.2f} m, '
                  f'total displacement {np.linalg.norm(ours[end-1,fb]-ours[start,fb]):.2f} m')
            lead_in = max(0,start-5)
            yield f'German learning match, spell {spell}  |  {label}', ours[lead_in:end], theirs[lead_in:end], ball[lead_in:end], fb, (), (), 5
            if len(found)==2:
                return
    raise ValueError('Both reference examples were not found.')


def record(path, clips, *, setup_seconds=0, references=None):
    fig, ax = plt.subplots(figsize=(12,8), dpi=100)
    fig.patch.set_facecolor('#101c26')
    ax.set_facecolor('#244838')
    ax.set_position([.07,.13,.86,.76])
    ax.set(xlim=(-2,107), ylim=(-2,70), aspect='equal', xticks=[], yticks=[])
    for x,y in [
        ([0,105,105,0,0],[0,0,68,68,0]),
        ([52.5,52.5],[0,68]),
        ([0,16.5,16.5,0],[13.84,13.84,54.16,54.16]),
        ([105,88.5,88.5,105],[13.84,13.84,54.16,54.16]),
    ]:
        ax.plot(x,y,color='#93b5a1',alpha=.65)
    ax.add_patch(plt.Circle((52.5,34),9.15,fill=False,color='#93b5a1',alpha=.65))
    home = ax.scatter([],[],s=90,color='#7acaff',zorder=3)
    away = ax.scatter([],[],s=80,color='#e18a76',zorder=3)
    marker = ax.scatter([],[],s=220,facecolor='none',edgecolor='#ffe07c',linewidth=2.5,zorder=4)
    ball_artist = ax.scatter([],[],s=32,color='white',edgecolor='#101c26',zorder=6)
    trail, = ax.plot([],[],color='#ffe07c',lw=2,alpha=.75)
    reference, = ax.plot([],[],color='#79e4d2',lw=2,alpha=.85)
    reference_dot = ax.scatter([],[],s=190,facecolor='none',edgecolor='#79e4d2',linewidth=2.2,zorder=4)
    intent, = ax.plot([],[],color='#ffe07c',lw=1.5,ls='--',alpha=.8)
    labels = [ax.text(0,0,'',color='white',size=8,ha='center',va='center',zorder=5) for _ in range(11)]
    title = fig.text(.07,.93,'',size=19,color='white',weight='bold')
    status = fig.text(.07,.083,'',size=13,color='#ffe07c')
    detail = fig.text(.07,.047,'',size=11,color='#d7e5ec')
    writer = FFMpegWriter(fps=10, codec='libx264', extra_args=['-pix_fmt','yuv420p','-movflags','+faststart'])
    with writer.saving(fig,path,100):
        for name, us, them, ball, fb, decisions, events, fps in clips:
            title.set_text(name)
            pro = references.get(name) if references else None
            for i in range(len(ball)):
                t = i/fps
                home.set_offsets(us[i])
                away.set_offsets(them[i])
                marker.set_offsets(us[i,fb:fb+1])
                ball_artist.set_offsets(ball[i:i+1,:2])
                trail.set_data(*us[:i+1,fb].T)
                if pro is not None:
                    reference.set_data(*pro[:i+1].T)
                    reference_dot.set_offsets(pro[i:i+1])
                else:
                    reference.set_data([],[])
                    reference_dot.set_offsets(np.empty((0,2)))
                for j, label in enumerate(labels):
                    label.set_position(us[i,j])
                    label.set_text(str(j))
                    label.set_color('#122331')
                intent.set_data([],[])
                thought = next((q for q in reversed(decisions) if q.who == fb and q.t<=t+1e-4),None)
                fb_action = 'Full-back highlighted'
                if thought is not None:
                    q = thought.chose
                    delta = np.linalg.norm(us[i,fb] - [q.x,q.y])
                    label = ('hold position' if q.kind == 0 and delta < .5 else
                             'move to support' if q.kind == 0 else 'seek the ball' if q.kind == 1 else
                             ('lofted pass' if q.kind == 3 else ('ground pass','carry','shoot')[(2,4,5).index(q.kind)]))
                    fb_action = f'LB {label}  |  target ({q.x:.1f}, {q.y:.1f})'
                    if q.kind != 0 or delta >= .5:
                        intent.set_data(*np.array([us[i,fb],[q.x,q.y]]).T)
                if i == 0 and setup_seconds:
                    status.set_text('Starting positions  •  LB #1 circled, white dot is the ball')
                    detail.set_text('Setup view  •  Live play starts at 0.0s')
                    for _ in range(round(setup_seconds*10)):
                        writer.grab_frame()
                status.set_text(f'{t:04.1f}s  •  {fb_action}')
                event = next((e for e in reversed(events) if e.t <= t and e.what in (1,2)),None)
                if decisions:
                    note = 'Home attacks right  •  White dot is ball'
                    if event is not None:
                        action = 'receives' if event.what == 2 else 'plays a lofted ball' if event.kind == 3 else 'plays a ground ball'
                        note = f'Player {event.who} {action}  •  {event.t:.2f}s'
                else:
                    note = 'Professional player tracking  •  Home attacks right  •  Fitted position labels'
                centre = next((q for q in reversed(decisions) if q.who == 2 and q.t<=t+1e-4),None)
                if centre is not None:
                    choice = centre.chose
                    action = {'go':'support or hold', 'win':'seek ball', 'pass':'ground pass',
                              'cross':'lofted pass', 'carry':'carry', 'shoot':'shoot'}[lab.KINDS[choice.kind]]
                    target = f' to #{choice.who}' if choice.kind in (2,3) and choice.who >= 0 else ''
                    note = f'CB #{centre.who}: {action}{target}  |  {note}'
                detail.set_text("Gold: our full-back  •  Teal: professional  •  Recorded ball and other players" if pro is not None else note)
                for _ in range(10//fps):
                    writer.grab_frame()
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--german', type=Path)
    args = parser.parse_args()
    clips = professional_clips(args.german) if args.german else practice_clips()
    record(args.output, clips, setup_seconds=0 if args.german else 1)
