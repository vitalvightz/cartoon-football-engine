import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
import sys,random,hashlib,time; sys.path.insert(0,sys.argv[1]); import engine
t=time.time(); st=engine.new(); h,a=engine.fixtures()[0][0]
m=engine.match(st,h,a,random.Random(int(sys.argv[2]))); print(sys.argv[1][-12:],m.get('score'),hashlib.md5(repr(sorted(m.items(),key=str)).encode()).hexdigest()[:12],round(time.time()-t),'s')
