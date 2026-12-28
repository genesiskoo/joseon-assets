from pathlib import Path
import gc, numpy as np, json,hashlib
from PIL import Image
D=Path(__file__).resolve().parents[1]/'data'
P=Path('C:/workspace/joseon')
def read(n):return json.loads((D/n).read_text(encoding='utf8'))
sheets=read('source_inventory.json')['other_sources']['sheets']
for s in sheets:
    w,h=s['cell']; nx,ny=s['grid']
    assert [nx*w,ny*h]==s['pixels'] and s['frames']<=nx*ny
    with Image.open(P/s['path']) as im:
        a=np.asarray(im)
        if a.ndim==2:a=a[:,:,None]
        assert a.shape[:2]==(h*ny,w*nx)
        assert im.mode in ['RGBA','RGB','LA','P','L'],im.mode
        keys=[];blank=[];diff=[];prev=None
        for i in range(s['frames']):
            x,y=i%nx,i//nx
            v=a[y*h:(y+1)*h,x*w:(x+1)*w,:]
            if (im.mode.endswith('A') and v[:,:,-1].max()==0) or (im.mode=='P' and isinstance(im.info.get('transparency'),int) and np.all(v==im.info['transparency'])):blank.append(i)
            sig=hashlib.blake2s(v.tobytes(),digest_size=12).hexdigest()
            keys.append(sig)
            if prev is not None and sig==prev:diff.append(i)
            prev=sig
        s.update(mode=im.mode,empty=blank,unique=len(set(keys)),repeats=diff,ends_equal=keys[0]==keys[-1])
        del v,a
    gc.collect()
    print(s['path'],s['unique'],len(blank),len(diff),flush=True)
(D/'sprites.json').write_text(json.dumps(sheets,ensure_ascii=False,indent=2),encoding='utf8')
shots={}
for r in read('measurements.json'):
    k=r['model']+'__'+r['clip']
    with Image.open(D.parent/'shots'/(k+'.jpg')) as im:
        assert im.size==(1600,320)
        data=np.asarray(im)
        cells=[data[:,320*i:320*(i+1)] for i in range(5)]
        shots[k]={'sigma_min':round(min(float(np.std(c)) for c in cells),2),'adj_diff':[round(float(np.abs(u.astype(np.int16)-v).mean()),3) for u,v in zip(cells,cells[1:])]}
print('시트',len(sheets),sum(s['frames'] for s in sheets),'비어 있음',sum(len(s['empty']) for s in sheets))
print('장면',len(shots),sum(1 for v in shots.values() if v['sigma_min']<1))
(D/'shot_check.json').write_text(json.dumps(shots,ensure_ascii=False),encoding='utf8')
