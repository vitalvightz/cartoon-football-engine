// Run the existing practice.play build's embedded C++ and the same default
// team/shape/rating packing as watch.html, without a browser. No new runtime.
const fs=require('fs'); const html=fs.readFileSync(process.argv[2],'utf8');const a=html.indexOf('const D=')+8,b=html.indexOf(', $=i=>',a);const D=JSON.parse(html.slice(a,b)),A=D.sim.ask;
const no=()=>0;let x; const time=(a,b,p)=>{new DataView(x.memory.buffer).setBigUint64(p,BigInt(Math.round(performance.now()*1e6)),true);return 0};
(async()=>{
 x=(await WebAssembly.instantiate(Buffer.from(D.sim.wasm,'base64'),{wasi_snapshot_preview1:{fd_close:no,fd_seek:no,fd_write:no,clock_time_get:time}})).instance.exports;x._initialize();
 const u=new Uint8Array(A.size),v=new DataView(u.buffer),f=(o,q)=>v.setFloat32(o,q,true),d=(o,q)=>v.setFloat64(o,q,true);
 for(let t=0;t<2;t++){let club=Object.keys(D.sim.clubs)[t],T=D.sim.clubs[club],s=T.shapes[T.usual],plan=D.sim.plans[t?'counter':'balanced'],o=A.sides+t*A.side,w=s.wide[0]+(s.wide[1]-s.wide[0])*plan.width;
 D.sim.dials.forEach((n,k)=>f(o+4*k,plan[n]));for(let k=0;k<11;k++){[s.dx[k],s.dy[k]*w,s.ox[k],s.oy[k]].forEach((x,n)=>f(o+4*(D.sim.dials.length+11*n+k),x));f(o+A.knows+4*k,s.knows[k]);D.sim.attrs.forEach((_,n)=>d(o+A.who+8*(k*D.sim.attrs.length+n),T.men[s.who[k]][n]/99))}
 }
 const S=A.start;d(S+A.start_ball_x,52.5);d(S+A.start_ball_y,34);v.setInt32(S+A.start_holder,-1,true);u[S+A.start_kick_off]=1;Object.keys(D.sim.weights).forEach((n,k)=>f(A.weights+4*k,D.sim.weights[n]));d(A.seed,1);
 const mem=()=>new Uint8Array(x.memory.buffer),lend=(u,f)=>{const p=x.malloc(u.length||1);mem().set(u,p);try{return f(p)}finally{x.free(p)}},n=x.malloc(A.counts);
 let w=lend(u,m=>{mem().copyWithin(x._ZN4mind1WE.value,m+A.weights,m+A.weights+4*Object.keys(D.sim.weights).length);return x.pitch_open(m+A.sides,m+A.start,m+A.on,1n,0,0,1)});
 x.pitch_go(w,Number(process.argv[4]||20.6),n);const counts=[...new Int32Array(x.memory.buffer,n,3)],z=counts.map((q,k)=>q*D.size['FTE'[k]]),out=z.map(q=>x.malloc(q||1));
 lend(new Uint8Array(new Int32Array([0,0,0]).buffer),h=>x.pitch_read(w,h,...out));for(let k=0;k<3;k++)fs.writeFileSync(process.argv[3]+'.'+'FTE'[k],mem().slice(out[k],out[k]+z[k]));
 const get=(who,t)=>lend(new Uint8Array(D.size.I),p=>x.pitch_inside(w,who,t,p)?mem().slice(p,p+D.size.I):null);
 for(const t of [14.0,14.9,15.9,16.0,16.05,16.08,16.1,16.2,17.0,18.0,19.0]){let b=get(13,t);if(b)fs.writeFileSync(process.argv[3]+'.note-'+t,b)}
 if(Number(process.argv[4]||20.6)>100)for(const t of [103.8,104.3,105.9,106.1,107.6,108.9,109.1])for(const who of [12,13,14,16]){let b=get(who,t);if(b)fs.writeFileSync(process.argv[3]+'.note-'+who+'-'+t,b)}
 x.pitch_free(w);
})().catch(e=>{console.error(e);process.exit(1)});
