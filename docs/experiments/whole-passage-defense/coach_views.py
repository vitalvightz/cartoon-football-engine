import json,csv,math,pathlib
d=pathlib.Path(__file__).resolve().parent.parent
p=d/'archive'
cases=[('Runner0', 'mixed-runner_moves-0-0-0', (0,.8,1.5,3,4.8)),('Mirror 1, two roles','mixed-runner_moves-1-0-3',(0,.8,1.5,3,4.8)),('Full roster runner0','mixed-runner_moves-0-1-0',(0,.8,1.5,3,4.8)),('Wide0','mixed-wide-0-0-0',(0,.8,1.5,3,5.6))]
# full-pitch common scale in every tile; labels on actual players
W,H=105,68;scale=2.4;ww,hh=W*scale,H*scale
for title,name,times in cases:
 R=json.loads((d/(name+'.json')).read_text());out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(4*(ww+14)+14)}" height="{int((hh+22)*len(times)+55)}" viewBox="0 0 {int(4*(ww+14)+14)} {int((hh+22)*len(times)+55)}"><rect width="100%" height="100%" fill="#111922"/><text x="14" y="19" font-size="15" fill="white" font-family="sans-serif">{title}: same native scene, four brains</text>']
 for k,label in enumerate(['BB baseline both','EB experimental defenders','BE experimental attackers','EE experimental both']):
  out.append(f'<text x="{k*(ww+14)+14}" y="39" fill="white" font-size="12" font-family="sans-serif">{label}</text>')
  for n,t in enumerate(times):
   z=min(R[k]['frames'],key=lambda q:abs(q['t']-t));xx=k*(ww+14)+14;yy=n*(hh+22)+52
   out.append(f'<g transform="translate({xx},{yy})"><rect width="{ww}" height="{hh}" fill="#12392e" stroke="#a0b7a1"/><rect width="{16.5*scale}" height="{40.3*scale}" y="{13.85*scale}" fill="none" stroke="#a0b7a1"/><rect x="{(W-16.5)*scale}" width="{16.5*scale}" height="{40.3*scale}" y="{13.85*scale}" fill="none" stroke="#a0b7a1"/><line x1="{ww/2}" x2="{ww/2}" y1="0" y2="{hh}" stroke="#829f8b"/><circle cx="{ww/2}" cy="{hh/2}" r="{9.15*scale}" fill="none" stroke="#829f8b"/><text x="3" y="12" font-size="10" fill="white" font-family="sans-serif">{z["t"]:.1f}s</text>')
   for j,(x,y) in enumerate(zip(z['x'],z['y'])):
    if x<-50:continue
    co='#65e7ff' if j<11 else '#ffb54d';out.append(f'<circle cx="{x*scale}" cy="{y*scale}" r="{4 if j==z["holder"] else 3}" fill="{co}"/><text x="{x*scale+4}" y="{y*scale-4}" fill="{co}" font-size="7" font-family="sans-serif">{j}</text>')
   out.append(f'<circle cx="{z["ball"][0]*scale}" cy="{z["ball"][1]*scale}" r="2" fill="white"/></g>')
 out.append('</svg>');(p/(name+'.svg')).write_text(''.join(out))
# Compact machine-readable main individual thought sequences; full raw menus in evidence bundle.
with open(p/'CB_THOUGHTS.csv','w') as f:
 w=csv.writer(f);w.writerow(['trace','t','who','actual_holder','perceived_holder','ball_age','gaze','self_actual','carrier_actual','partner_actual','carrier_seen','partner_seen','carrier_memory','partner_memory','carrier_age','partner_age','carrier_uncertainty','partner_uncertainty','carrier_forecast_0','carrier_forecast_1','partner_forecast_0','partner_forecast_1','chosen_kind_who_x_y_pace_worth_gain_price_effort','best_raw_option','chosen_index','felt_chosen','doubt','sure','kept'])
 for pattern in ['runner_moves-0-0-*-0.json','runner_moves-0-0-*-3.json','runner_moves-1-0-*-3.json','runner_moves-0-1-*-0.json','wide-0-0-*-0.json']:
  for src in sorted(d.glob(pattern)):
   if 'passage' in src.name: continue
   alt=d/'primary-traces'/src.name
   if alt.exists():src=alt
   A=json.loads(src.read_text())
   if not isinstance(A,list):continue
   for a in A:
    if a.get('who') not in (2,3):continue
    i=a['who'];m=5-i;c=20;best=max(a['options'],key=lambda q:q[5],default=[]);j=a['choice']
    w.writerow([src.name,a['t'],i,a['holder'],a['perceived_holder'],a['ball_age'],a['gaze'],a['actual'][i],a['actual'][c],a['actual'][m],a['seen'][c],a['seen'][m],a['memory'][c],a['memory'][m],a['age'][c],a['age'][m],a['unsure'][c],a['unsure'][m],a['forecast'][c],a['forecast'][c+22],a['forecast'][m],a['forecast'][m+22],a['chosen'],best,j,a['felt'][j] if 0<=j<len(a['felt']) else '',a['doubt'],a['sure'],a['kept']])
