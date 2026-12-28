"""원본 40개 GLB, 304개 클립. 별도 시안·시험 자산 제외."""
import bpy,sys,json,runpy,gc,traceback,time
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'data'
P=Path('C:/workspace/joseon')
src=json.loads((D/'source_inventory.json').read_text(encoding='utf-8'))
J=D/'blender'
J.mkdir(exist_ok=True)
start=time.time()
summary=[]
for e in src['glb_inventory']:
    if not e['embedded'] or not e['path'].startswith('assets/'):continue
    p=P/e['path']
    file=J/(p.stem+'.json')
    try:
        if not file.exists():
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sys.argv=['blender','--','--src='+str(p),'--json='+str(file)]
            runpy.run_path(str(P/'tools/blender/mesh_audit.py'),run_name='__main__')
        rec=json.loads(file.read_text(encoding='utf-8'))
        assert Path(rec['src'])==p
        diff=sorted(set(e['embedded'])^set(rec['clips']))
        summary.append(dict(path=e['path'],id=p.stem,clips=len(rec['clips']),diff=diff,unweighted=sum(m['unweighted'] for m in rec['meshes'])))
        print('GLB_DONE',len(summary),p.stem,round(time.time()-start,1),diff,flush=True)
    except Exception:
        traceback.print_exc()
    gc.collect()
(D/'blender_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding='utf-8')
print('BLENDER_TOTAL',len(summary),sum(x['clips'] for x in summary),sum(x['unweighted'] for x in summary),flush=True)
