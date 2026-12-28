"""The comparisons worth seeing, from results/*.json -> results/comparison.png"""
import json
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent/'results'; E,F=(json.loads((R/f'{n}.json').read_text()) for n in ('engine','reference'))
BLUE,ORANGE,AQUA,INK,SOFT,LINE='#257de0','#f47230','#00b894','#191919','#666666','#e7e7e7'
plt.rcParams.update({'font.family':'sans-serif','font.size':9,'axes.edgecolor':LINE,'axes.labelcolor':SOFT,'xtick.color':SOFT,'ytick.color':SOFT,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':LINE,'axes.axisbelow':True,'legend.frameon':False})
fig,((a,b),(c,d))=plt.subplots(2,2,figsize=(11,7.6))
def named(ax,title,x,y): ax.set_title(title,loc='left',fontsize=10,fontweight='bold'); ax.set_xlabel(x); ax.set_ylabel(y)

go=F['arms']['let_go']; ms=[n/.24 for n in range(121)]
a.plot(ms,[100*v for v in go['relaxed']['hand'][:121]],color=BLUE,lw=2,label='Reference, relaxed'); a.plot(ms,[100*v for v in go['braced']['hand'][:121]],color=ORANGE,lw=2,label='Reference, braced')
a.plot(ms,[100*v for v in go['relaxed']['models']['engine_rule'][:121]],color=INK,lw=2,label='Engine, whatever its state'); a.legend(); named(a,'A hand let go 10 cm out of place','ms after letting go','distance from rest, cm')

run=next(r for r in E['running'] if r['asked']==3.8)['yaw']; t=[n/.24 for n in range(240)]
for k,col in (('arms',BLUE),('legs',ORANGE),('whole',INK)): b.plot(t,run[k][:240],color=col,lw=2,label=dict(arms='Arms',legs='Legs',whole='Whole body')[k])
for s in (-1,1): b.axhline(s*2.4,color=SOFT,lw=1,ls=(0,(4,3)),label=None if s>0 else 'People: peak of arms, and of legs')
b.set_ylim(-6,9.5); b.legend(ncol=2,loc='upper left'); named(b,'Turning about the upright axis at 13.7 km/h, engine','ms','kg m²/s')

steps=E['sprint']['pro']['steps'][:6]; x=range(1,len(steps)+1)
c.axhspan(152,176,xmax=.5,color=BLUE,alpha=.15,lw=0); c.axhspan(62,80,xmax=.5,color=ORANGE,alpha=.2,lw=0)
c.plot(x,[s['contact_ms'] for s in steps],color=BLUE,lw=2,marker='o',ms=8,label='Foot on the ground'); c.plot(x,[s['flight_ms'] for s in steps],color=ORANGE,lw=2,marker='o',ms=8,label='In the air'); c.set_xlim(.5,6.5); c.set_ylim(-8,250); c.legend(loc='upper right'); named(c,'First steps of a sprint, engine (bands: professionals\' first three)','step','ms')

rates=['120','240','480','960']; law=F['contact_laws']['limb']
d.plot(range(4),[law['engine'][r]['restitution'] for r in rates],color=INK,lw=2,marker='o',ms=8,label='Engine\'s explicit law'); d.plot(range(4),[law['implicit'][r]['restitution'] for r in rates],color=AQUA,lw=2,marker='o',ms=8,label='Same law, implicit')
d.axhline(1,color=SOFT,lw=1,ls=(0,(4,3))); d.text(3.1,1.03,'above this a blow makes energy',ha='right',fontsize=8,color=SOFT); d.set_xticks(range(4),rates); d.set_ylim(0,2.3); d.legend(); named(d,'If a 2.3 kg limb took a trunk\'s blow itself: rebound','ticks a second','share of its speed')
fig.tight_layout(h_pad=2.2,w_pad=2.4); fig.savefig(R/'comparison.png',dpi=130)
