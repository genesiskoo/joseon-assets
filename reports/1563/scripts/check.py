"""원본을 건드리지 않고 실제 모델을 한 번씩 격리 실행한다."""
import sys, pathlib, json, subprocess, os, time, re
R=pathlib.Path(__file__).resolve().parents[1]
P=pathlib.Path('C:/workspace/joseon')
G='C:/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe'
def launch(name, args, limit=1200):
    print('시작',name,flush=True)
    tm=time.time()
    with (R/'raw'/(name+'.log')).open('wb') as f:
        try:
            res=subprocess.run([G,'--headless','--path',str(P),'--log-file',str(R/'raw'/(name+'.engine.log')), *args], cwd=P, stdout=f,stderr=subprocess.STDOUT,timeout=limit,creationflags=0x08000000)
            code=res.returncode
        except subprocess.TimeoutExpired:code=-100
    raw=(R/'raw'/(name+'.log')).read_text(encoding='utf-8',errors='replace')
    errors=[s for s in raw.splitlines() if 'ERROR:' in s or 'Parse Error:' in s]
    row=dict(name=name,rc=code,seconds=round(time.time()-tm,1),errors=errors)
    print(json.dumps(row,ensure_ascii=False)[:450],flush=True)
    with (R/'data'/'runner.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps(row,ensure_ascii=False)+'\n')
    return code
def probe(name,script,*args):
    return launch(name,['--fixed-fps','60','-s','res://tools/'+script+'.gd','--',*args])
if __name__=='__main__':
    for block in sys.argv[1:]:
        if block=='weapons':
            for f in sorted((P/'data/models').glob('*.tres')):
                if re.search('^weapon_scene = ',f.read_text(encoding='utf8'),re.M):
                    probe('blend_'+f.stem,'blend_probe','--model='+f.stem,'--json='+str(R/'data'/('blend_'+f.stem+'.json')))
        elif block=='springs':
            for m in ['doho','gwisae']:
                probe('cloth_'+m,'skin_stretch_probe','--model='+m,'--json='+str(R/'data'/('cloth_'+m+'.json')))
        elif block=='procs':
            for m in ['test_float_motion','test_step_weight','test_animation_sample','test_animation_clock','test_enemy_anim_audit','test_doho_combat_audit']:
                launch(m,['-s','res://tests/'+m+'.gd'])
        elif block=='scan':
            launch('scan',['--fixed-fps','60','-s',str(R/'scripts/scan.gd'),'--','--dir='+str(R).replace('\\','/')])
        else:raise ValueError(block)
