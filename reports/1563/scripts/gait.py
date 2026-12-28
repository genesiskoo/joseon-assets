"""#1563 실제 실행 파일 한 프로세스. 재집계만 할 때 --reuse."""
import csv,json,math,pathlib,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1]
EXE=pathlib.Path(r'C:\Program Files (x86)\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe')
if '--reuse' not in sys.argv:
    p=subprocess.run([str(EXE),'--headless','--fixed-fps','60','--path',r'C:\workspace\joseon','--log-file',str(R/'raw/gait_engine.log'),'-s',str(R/'scripts/gait.gd')],capture_output=True,timeout=165)
    out=p.stdout+b'\n'+p.stderr
    (R/'raw/gait_run.log').write_bytes(out)
    if p.returncode or b'GAIT_DONE' not in out or b'SCRIPT ERROR' in out:
        print(out.decode('utf8','replace')[-3200:])
        raise SystemExit(1)

def measure(poses,hz,skip=.25):
    total=[];windows=0;details={}
    first=int(skip*hz)
    for name,pts in poses.items():
        y=[p[1] for p in pts[first:]]
        floor=min(y);tol=max(.01,min(.03,(max(y)-floor)*.1))
        win=[];directions=[];nw=0
        for k in range(first,len(pts)+1):
            if k<len(pts) and pts[k][1]<=floor+tol:
                win.append(k)
                continue
            if len(win)>=3 and win[0]!=first and k!=len(pts):
                cut=int(len(win)*.2)
                windows+=1;nw+=1
                for kk in win[cut+1:len(win)-cut]:
                    x,_,z=pts[kk]; px,_,pz=pts[kk-1]
                    directions.append(((z-pz)*hz*100,(x-px)*hz*100))
            win=[]
        total.extend(directions)
        details[name]=dict(windows=nw,low_cm=round(floor*100,3),tol_cm=round(tol*100,3),**sums(directions,nw,hz))
    return dict(windows=windows,**sums(total,windows,hz)),details

def sums(vs,nw,hz):
    if not vs:return dict(ticks=0,slip=None,forward=None,side_abs=None,per_step=None)
    dist=sum(math.hypot(z,x) for z,x in vs)
    return dict(ticks=len(vs),slip=round(dist/len(vs),3),forward=round(sum(z for z,x in vs)/len(vs),3),side_abs=round(sum(abs(x) for z,x in vs)/len(vs),3),per_step=round(dist/hz/nw,3))

rows=[];perbone=[];steady=[]
for line in (R/'raw/gait_samples.jsonl').read_text('utf8').splitlines():
    r=json.loads(line); poses=r.pop('points')
    r['clamp_forward']=round((r['speed']-r['natural']*r['rate']*r['size'])*100,3)
    for which,suffix in [('foot','foot'),('toe','toebase')]:
        pts={k:v for k,v in poses.items() if k.lower().endswith(suffix)}
        if not pts:continue
        result,details=measure(pts,r['hz'])
        rows.append(dict(**r,point=which,**result))
        steady_result,_=measure(pts,r['hz'],1.0)
        selected='toe' if r['clip_file'] and any(k.lower().endswith('toebase') for k in poses) else 'foot'
        if which==selected:
            steady.append(dict(**r,point=which,gallery_slip=result['slip'],**steady_result))
        for bone,d in details.items():perbone.append(dict(**r,bone=bone,**d))
        if r['enemy'] in ('gaksi_gwisin','hollin_yeogung_bow2','boss_gumiho'):
            print(r['enemy'],r['mode'],r['clip'],round(r['rate'],4),which,result)
for name,items in [('gait',rows),('gait_bones',perbone),('gait_steady',steady)]:
    with (R/'data'/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]))
        w.writeheader();w.writerows(items)
print('steady missing',sum(r['slip'] is None for r in steady))
print('rows',len(rows),'missing',sum(r['slip'] is None for r in rows))
