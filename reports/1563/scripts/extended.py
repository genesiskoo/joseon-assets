from check import *
probe('doho_v5','doho_combat_audit','--v5','--json='+str(R/'data/doho_v5.json'),'--md='+str(R/'doho_v5.md'))
for name in ['bandit_v2','bandit_v2_dagger','talisman_master_v2','plague_miner','paper_soldier','gwisae','doho','hollin_yeogung','hollin_yeogung_spear']:
    m=json.loads((R/'data'/(name+'.model.json')).read_text(encoding='utf8'))
    pairs=['walk>idle','idle>walk']
    if m['mapping']['run'] and m['run_at']<50:pairs+=['walk>run','run>walk']
    probe('walk_blend_'+name,'blend_probe','--model='+name,'--pairs='+','.join(pairs),'--json='+str(R/'data'/('walk_blend_'+name+'.json')))
