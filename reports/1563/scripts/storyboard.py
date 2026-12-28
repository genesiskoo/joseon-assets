from measure import *
out={}
direction=np.array([-.72,.57,.70]);direction/=np.linalg.norm(direction)
right=np.cross([0,1,0],direction);right/=np.linalg.norm(right)
up=np.cross(direction,right)
for row in read('measurements.json'):
    key,c=row['model'],row['clip']
    out.setdefault(key,{})
    m=read(key+'.model.json')
    act=m['clips'][c]
    n=act['uniform']; peak=act['impact']
    ids=[0,n//4,n//2,3*n//4,n-1]
    if row['loop']: ids=[n-2,n-1,0,1,n//2]
    if peak!=None:ids=[n//8,max(0,int(round(peak*n))-2),n,min(n-1,int(round(peak*n))+3),n-2]
    if row['stretch_px']>=16 and row['stretch_frame'] not in ids and not row['loop']:
        if peak==None: ids[2]=row['stretch_frame']
        else:ids[4]=row['stretch_frame']
        ids.sort(key=lambda i:i if i<n else peak*n+(i-n)*.25)
    if c=='slam' and key=='dueoksini':ids=[n//3,n//2-2,n,n+8,n+24]
    times=[min(act['length'],i/60) if i<n else peak*act['length']+(i-n)/240 for i in ids]
    out[key][c]={'indices':ids,'times':times}
for key,clips in out.items():
    m=read(key+'.model.json')
    f,world,mat,ed,rest,own,masks=setup(m)
    for c,d in clips.items():
        act=m['clips'][c]
        f.seek(act['offset'])
        tf=tr(np.fromfile(f,'<f4',act['samples']*len(m['names'])*12)).reshape(act['samples'],len(m['names']),4,4)
        poses=world@tf[d['indices']]
        transforms=poses[:,m['bind_bones'],:3,:].transpose(1,3,0,2).copy().reshape(-1,len(poses)*3)
        p=(mat@transforms).reshape(-1,3)
        a,b=p@right,p@up
        center=right*(a.min()+a.max())*.5+up*(b.min()+b.max())*.5
        d['center']=center.tolist()
        d['size']=max(np.ptp(a),np.ptp(b))*(1.35 if m['weapon'] else 1.18)
        d['direction']=direction.tolist()
    f.close()
write('storyboard.json',out)
print('사진 준비',len(out),sum(len(x) for x in out.values()))
