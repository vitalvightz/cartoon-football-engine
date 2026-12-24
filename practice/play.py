"""The sandbox: python3 -m practice.play, then open http://localhost:8000

Drag players and the ball, change ratings, tiredness, formations and tactics, run it, tap a player to see why he did what he did.
Nothing here changes the game. Needs python3 with this repo's packages, and g++.

python3 -m practice.play build OUT.html     one file that needs nothing else, with the C++ inside it (needs: pip install ziglang).
The public link is built this way by .github/workflows/sandbox.yml whenever the main branch changes."""
import json, subprocess, sys, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from practice import lab

def browser():
    """The same C++ as lab.lib(), built to run inside a web page."""
    parts=[str(p) for p in sorted(lab.HERE.glob('**/*.cpp'))]
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'pitch.wasm'; subprocess.run([sys.executable,'-m','ziglang','c++','-target','wasm32-wasi','-mexec-model=reactor','-std=c++17','-O3','-msimd128','-ffast-math','-fno-associative-math','-fno-exceptions','-fno-rtti','-s',
            *['-Wl,--export='+n for n in 'pitch_run pitch_read pitch_free malloc free _ZN4mind1WE'.split()],*parts,'-o',str(out)],check=True); return out.read_bytes()
PAGE=None
class Page(BaseHTTPRequestHandler):
    def reply(self,code,kind,body): self.send_response(code); self.send_header('Content-Type',kind); self.end_headers(); self.wfile.write(body.encode())
    def do_GET(self): self.reply(200,'text/html; charset=utf-8',PAGE) if self.path=='/' else self.reply(404,'text/plain','')
    def do_POST(self):
        F,T,E,_=lab.answer(self.rfile.read(int(self.headers['Content-Length']))); self.reply(200,'application/json',json.dumps(dict(F=lab._raw(F),T=lab._raw(T),E=lab._raw(E))))
    def log_message(self,*a): pass
if __name__=='__main__':
    if sys.argv[1:2]==['build']: Path(sys.argv[2]).write_text(lab.sandbox(browser()))
    else: PAGE=lab.sandbox(); port=int(sys.argv[1]) if sys.argv[1:] else 8000; print(f'Open http://localhost:{port}   (Ctrl+C stops it)'); HTTPServer(('127.0.0.1',port),Page).serve_forever()
