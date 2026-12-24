"""Try the practice pitch yourself: python3 -m practice.play, then open http://localhost:8000

Pick the clubs, move the sliders, press Play. Nothing here changes the game. Needs python3 with this repo's packages, and g++."""
import html, sys, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from practice import lab
from tactics import START_SHAPES

DIALS=dict(directness='Short or long passes',tempo='Slow or quick',width='Narrow or wide',risk='Careful or bold',on_win='Winning it: keep it or break',height='Defend deep or high',press='Sit off or press',on_loss='Losing it: drop or hunt',strict='Free or strict places')
def pick(name,choices,chosen): return f'<select name={name}>'+''.join(f'<option{" selected" if c==chosen else ""}>{html.escape(c)}</option>' for c in choices)+'</select>'
def slider(name,words,value,low,high): step=(high-low)/100; return f'<label>{words}<input type=range name={name} min={low} max={high} step={step} value={value}></label>'
def form():
    usual=lab.Weights.in_dll(lab.lib(),'_ZN4mind1WE'); clubs=sorted(START_SHAPES); shapes=['usual',*sorted(set(START_SHAPES.values()))]; teams=''
    for t,club in (('a',clubs[0]),('b',clubs[1])):
        teams+=f'<fieldset><legend>{"Home" if t=="a" else "Away"}</legend>{pick(t+"_club",clubs,club)} {pick(t+"_shape",shapes,"usual")}'+''.join(slider(f'{t}_{d}',w,.5,0,1) for d,w in DIALS.items())+'</fieldset>'
    brain=''.join(slider('w_'+n,n,round(getattr(usual,n),6),0,round(3*getattr(usual,n),6) or 1) for n,_ in lab.Weights._fields_)
    return f'''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Practice pitch</title><style>body{{font:15px system-ui;margin:0;display:flex;flex-wrap:wrap}}form{{width:300px;padding:12px;box-sizing:border-box}}
iframe{{flex:1;min-width:320px;height:100vh;border:0}}label{{display:flex;justify-content:space-between;gap:8px;margin:6px 0}}input[type=range]{{width:110px}}fieldset{{margin:0 0 10px}}button{{font-size:18px;width:100%;padding:8px}}</style>
<form action=/watch target=pitch>{teams}<label>Seconds<input name=seconds type=number value=60 min=10 max=600></label><label>Game number (same number, same game)<input name=seed type=number value=1 min=1 style="width:70px"></label>
<button>Play</button><details><summary>Inside the brain (advanced)</summary>{brain}</details></form><iframe name=pitch></iframe>'''
def watch(q):
    team=lambda t: (q[t+'_club'],None if q[t+'_shape']=='usual' else q[t+'_shape']); (a,fa),(b,fb)=team('a'),team('b')
    side=lambda t,club,shape: lab.side(club,formation=shape,**{d:float(q[f'{t}_{d}']) for d in DIALS})
    run=lab.play(side('a',a,fa),side('b',b,fb),max(10,min(600,int(q['seconds']))),int(q['seed']),weights={k[2:]:float(v) for k,v in q.items() if k[:2]=='w_'})
    with tempfile.TemporaryDirectory() as d: out=Path(d)/'run.html'; lab.page(out,[(f'{a} v {b}','Tap a player to see what he chose, and why.',lab.names(a,fa),lab.names(b,fb),run)]); return out.read_text()
class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        u=urlparse(self.path)
        try: code,body=(200,form()) if u.path=='/' else (200,watch({k:v[0] for k,v in parse_qs(u.query).items()})) if u.path=='/watch' else (404,'')
        except Exception as e: code,body=500,f'<p>That did not work: {html.escape(repr(e))}'
        self.send_response(code); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body.encode())
    def log_message(self,*a): pass
if __name__=='__main__':
    port=int(sys.argv[1]) if sys.argv[1:] else 8000; print(f'Open http://localhost:{port}   (Ctrl+C stops it)'); HTTPServer(('127.0.0.1',port),Page).serve_forever()
