from check import *
# 마지막 본진에서 외부 보고서 재현. 출력과 종료 코드를 함께 확인한다.
jobs=[
 ('contact','tools/probes/yacha_contact.gd',[]),
 ('enemy','tools/enemy_anim_audit.gd',['--json='+str(R/'data/enemy.json'),'--md='+str(R/'enemy.md')]),
 ('doho','tools/doho_combat_audit.gd',['--json='+str(R/'data/doho.json'),'--md='+str(R/'doho.md')]),
 ('doho_seam','tools/attack_seam.gd',['--model=doho','--clips=attack,attack2,attack3','--chains=attack>attack2>attack3','--json='+str(R/'data/doho_seam.json')]),
 ('gwisae_seam','tools/attack_seam.gd',['--model=gwisae','--clips=attack,attack2','--chains=attack>attack2','--json='+str(R/'data/gwisae_seam.json')]),
 ('doho_foot','tests/test_doho_moves.gd',[]),('villager','tests/test_villager_motion.gd',[]),('models','tests/test_models.gd',[])]
issues=[]
for name,script,args in jobs:
    rc=launch(name,['-s','res://'+script]+(['--']+args if args else []))
    raw=(R/'raw'/(name+'.log')).read_text(encoding='utf8')
    if rc!=0 or not raw.strip() or 'ERROR:' in raw or (script.startswith('tests/') and 'fails=0 PASS' not in raw):issues.append(name)
print('재검 중 문제',issues)
sys.exit(int(bool(issues)))
