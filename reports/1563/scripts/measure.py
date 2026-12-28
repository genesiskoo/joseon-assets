"""#1563, Godot에서 측정한 골격에 실제 스킨을 입혀 모든 표본 검사. 거리 단위 cm."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import json, numpy as np, scipy.sparse, re, time, sys
R=Path(__file__).resolve().parents[1]
D=R/'data'
def read(name):return json.loads((D/name).read_text(encoding='utf-8'))
def write(name,v):(D/name).write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
def fmt(x):return round(float(x),4)
def extrem(x,kind='max'):
    if len(x)==0:return None
    return fmt(getattr(np,kind)(x))
def bones(m,regex):
    return [i for i,n in enumerate(m['names']) if re.search(regex,n,re.I)]
def tr(x):
    a=x.reshape(-1,4,3)
    return np.concatenate([a.transpose(0,2,1),np.broadcast_to(np.array([0,0,0,1],np.float32),(len(a),1,4))],axis=1)
def setup(m):
    nv,ne,nl,nb=m['nv'],m['ne'],m['link_count'],len(m['bind_bones'])
    f=open(D/(m['key']+'.bin'),'rb')
    a=lambda count: np.fromfile(f,'<f4',count)
    pos=a(nv*3).reshape(-1,3)
    edges=np.fromfile(f,'<i4',2*ne).reshape(-1,2)
    own=np.fromfile(f,'<i4',nv)
    links=a(nl*3).reshape(-1,3)
    bind=tr(a(nb*12))
    world=tr(a(12))[0]
    assert f.tell()==min(c['offset'] for c in m['clips'].values())
    v,j=links[:,:2].astype(np.int32).T
    wt=links[:,2]
    assert len(v)>0 and v.max()<nv and v.min()>=0 and j.max()<nb and len(own)==nv and own.min()>=0
    wt=wt/np.bincount(v,weights=wt,minlength=nv)[v]
    xyz=np.empty((nv,4),np.float32);xyz[:,:3]=pos;xyz[:,3]=1.
    k=(np.einsum('ijk,ik->ij',bind[j],xyz[v])*wt[:,None]).astype('f')
    mat=scipy.sparse.csr_matrix((k.ravel(),(np.repeat(v,4),(4*j[:,None]+np.arange(4)).ravel())),(nv,nb*4))
    mat.eliminate_zeros()
    rest=np.linalg.norm((pos[edges[:,0]]-pos[edges[:,1]])@world[:3,:3].T,axis=1)
    used=np.unique(own)
    groups={'foot':r'(foot|toe(?:base|_end)?|leg\d+_low)$','left':r'(?:left|l_)hand$','right':r'(?:right|r_)hand$','head':r'head$'}
    ids={k:[b for b in bones(m,r) if b in used] for k,r in groups.items()}
    masks={k:np.flatnonzero(np.isin(own,v)) for k,v in ids.items() if v}
    return f,world,mat,edges,rest,own,masks
def scan(m):
    key=m['key']
    f,world,mat,ed,rest,own,masks=setup(m)
    rows=[]
    a,b=ed.T.astype(np.intp)
    names=m['names']
    hand=bones(m,r'(?:left|right|l_|r_)hand$')
    if not hand: hand=bones(m,r'head$')
    foot=bones(m,r'foot$|^Leg\d+_Low$')
    def bone(x):return names[x] if x>=0 else '-'
    for name,c in sorted(m['clips'].items(),key=lambda kv:kv[1]['offset']):
        start=c['offset']; n=c['samples']; F=c['uniform']; L=c['length']
        f.seek(start)
        tf=tr(np.fromfile(f,'<f4',n*len(names)*12)).reshape(n,len(names),4,4)
        assert np.all(np.isfinite(tf))
        poses=(world@tf)
        anim=poses[:F,:,:3,3]
        verts_tf=poses[:,m['bind_bones'],:3,:].transpose(1,3,0,2).copy().reshape(-1,n*3)
        levels={k:np.zeros(n) for k in ['body',*masks]}
        vmax=-1e4; wi=wj=0
        for low in range(0,n,48):
            high=min(n,low+48); steps=high-low
            p=(mat@verts_tf[:,low*3:high*3]).reshape(-1,steps,3)
            assert np.isfinite(p).all()
            levels['body'][low:high]=p[:,:,1].min(axis=0)*100
            for part,idx in masks.items():levels[part][low:high]=p[idx,:,1].min(axis=0)*100
            vec=p[a]-p[b]
            growth=np.sqrt(np.einsum('ijk,ijk->ij',vec,vec))-rest[:,None]
            k=int(growth.argmax())
            if growth.ravel()[k]>vmax:
                vmax=float(growth.ravel()[k]);wi=k//steps;wj=low+k%steps
        body=levels['body'][:F]
        sole=levels['foot'][:F] if 'foot' in levels else np.array([])
        motion=np.linalg.norm(np.diff(anim,axis=0),axis=-1)*100
        steps=motion.max(axis=1) if F>1 else np.zeros(1)
        rot=tf[:F,:,:3,:3].copy()
        rot/=np.maximum(np.linalg.norm(rot,axis=2,keepdims=True),1e-7)
        parents=np.array(m['parents']); yes=parents>=0
        rot[:,yes]=np.swapaxes(rot[:,parents[yes]],2,3)@rot[:,yes]
        def angle(x,y):
            dot=(np.einsum('...ij,...ij->...',x,y)-1)*.5
            return np.degrees(np.arccos(np.clip(dot,-1,1)))
        delta=angle(rot[:-1],rot[1:])
        q=np.unravel_index(int(delta.argmax()),delta.shape) if delta.size else (0,0)
        row={'model':key,'clip':name,'roles':[k for k,v in m['mapping'].items() if v==name],'length':fmt(L),'n':n,'loop':c['loop'],'attack':name in m['attacks'],'impact_frac':c['impact'],'source':'res' if c['source'] else 'glb',
         'stretch':fmt(vmax*100),'stretch_px':fmt(vmax*720/11),'stretch_frame':int(wj),'stretch_t':fmt(wj/60 if wj<F else (c['impact'] or 0)*L+(wj-F)/240),'edge':[bone(own[a[wi]]),bone(own[b[wi]])],
         'body_min':extrem(body,'min'),'body_max':extrem(body),'floor_max_frame':int(body.argmax()),'floor_min_frame':int(body.argmin()),
         'foot_min':extrem(sole,'min'),'foot_max':extrem(sole),'foot_mid':extrem(sole,'median'),
         'motion_cm':fmt(steps.max()),'motion_frame':int(steps.argmax()+1),'largest_joint_delta':fmt(delta[q]) if delta.size else 0.,'joint':bone(q[1]),'joint_frame':int(q[0]+1),
         'range_deg':fmt(angle(rot[:1],rot).max()),'tracks':c['tracks'],'keys':c['keys']}
        if c['loop'] and F>2:
            prev=F-1
            if L-prev/60<.5/60 and prev>1:prev-=1
            gap=angle(rot[prev],rot[0])
            j=int(gap.argmax())
            row.update(seam_deg=fmt(gap[j]),seam_joint=names[j],seam_cm=fmt(np.linalg.norm(anim[prev]-anim[0],axis=1).max()*100),
                seam_ratio=fmt(gap[j]/max(1.,float(np.max(delta[:,j])))),seam_stride=fmt((L-prev/60)*60))
        if c['impact'] is not None:
            t=L*c['impact']
            row.update(hit_sec=fmt(t))
            row['contact']={k:fmt(h[F]) for k,h in levels.items()}
            if n>F+1:
                row['hold']={k:fmt(abs(h[F:]).max()) for k,h in levels.items()}
                row['contact_series']={k:[fmt(v) for v in h[F:]] for k,h in levels.items() if k in ('right','left')}
            if hand and F>3:
                speeds=np.linalg.norm(np.diff(anim[:,hand,:],axis=0),axis=2)*60
                s=max(0,int(min(0.12,L*.2)*60));end=min(F-1,max(s+1,int((t+min(.35,L*.25))*60)+1))
                if end>s:
                    peak=np.unravel_index(int(speeds[s:end].argmax()),speeds[s:end].shape);u=s+peak[0]
                    row.update(effector=bone(hand[peak[1]]),peak_sec=fmt((u+.5)/60),peak_m_s=fmt(speeds[u,peak[1]]),peak_minus_hit=fmt((u+.5)/60-t))
        if len(sole):
            row['foot_max_frame']=int(sole.argmax())
            row['foot_min_frame']=int(sole.argmin())
            row['feet_over3_pct']=fmt(100*np.mean(sole>3))
        if foot and (name in ('walk','run') or {'walk','run'}&set(row['roles'])):
            centres=[]
            for j in foot:
                track=anim[:,j,:]
                h=track[:,1]
                qh=h.min()+np.clip(np.ptp(h)*.1,.01,.03)
                a0=np.diff(np.r_[False,h<=qh,False].astype(int))
                for st,en in zip(np.flatnonzero(a0==1),np.flatnonzero(a0==-1)):
                    if st==0 or en==F or en-st<3:continue
                    cut=int((en-st)*.2);x=track[st+cut:en-cut][:,[0,2]]
                    if len(x)>=2:centres.append(float(np.linalg.norm((x[-1]-x[0])*60/(len(x)-1))))
            row['stance_windows']=len(centres)
            row['stance_speed']=fmt(np.median(centres)) if centres else None
        rows.append(row)
    assert f.tell()==os.stat(f.name).st_size
    f.close()
    return rows
if __name__=='__main__':
    paths=sorted(D.glob('*.model.json'),key=lambda p:(p.name.split('.')[0] not in ('yacha','dueoksini','doho'),p.name))
    started=time.time()
    out=[]
    for p in paths:
        m=read(p.name)
        if not m['clips']:continue
        fn=m['key']+'.sample.json'
        if 'resume' in sys.argv and (D/fn).is_file():rows=read(fn)
        else:rows=scan(m);write(fn,rows)
        out.extend(rows)
        print(round(time.time()-started,1),m['key'],len(out),max(x['stretch_px'] for x in rows),[(x['clip'],x['contact'].get('left'),x['contact'].get('right')) for x in rows if 'hold' in x],flush=True)
    write('measurements.json',out)
    print('ALL_SAMPLES',len(out),sum(x['n'] for x in out))
