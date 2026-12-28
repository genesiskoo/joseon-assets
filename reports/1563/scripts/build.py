"""#1563 점검표를 최종 기록에서 생성한다. 외부 API를 쓰지 않는다."""
from pathlib import Path
from collections import Counter,defaultdict
import json,csv,sys,math,re
R=Path(__file__).resolve().parents[1];D=R/'data'
def read(f): return json.loads((D/f).read_text(encoding='utf-8'))
def tab(f):return list(csv.DictReader((D/f).open(encoding='utf-8-sig')))
def save(f,rows):
    with (R/f).open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.writer(h);w.writerows(rows)
inventory=read('source_inventory.json');defs=inventory['models']; stats=inventory['summary']
M={k:read(k+'.model.json') for k in defs}
assert len(M)==61 and sum(len(v['clips']) for v in M.values())==455
assert all(not m['problems'] and sorted(m['clips'])==sorted(defs[k]['final']) and m.get('unweighted',0)==0 for k,m in M.items())
assert all(not c['bad_targets'] and not c['empty_tracks'] and c['keys']>0 and not c['invalid'] for m in M.values() for c in m['clips'].values())
images=read('shot_check.json')
assert len(images)==455 and min(x['sigma_min'] for x in images.values())>1
shots=read('storyboard.json'); live=read('live.json')
assert len(live['loops'])==154 and all(0<=r['cross']<len(r['ticks']) for r in live['loops'])
assert len(live['code'])==7
loops={(r['model'],r['clip']):r['ticks'][r['cross']] for r in live['loops']}
mv=read('measurements.json'); assert len(mv)==455 and sum(i['n'] for i in mv)==76779
assert {(r['model'],r['clip'])for r in mv}=={(k,c)for k,m in M.items()for c in m['clips']}
source=read('blender_summary.json')
assert len(source)==40 and sum(q['clips'] for q in source)==304 and not any(q['diff'] for q in source)
springs={}
for m in ['doho','gwisae']:
    rows=read('cloth_'+m+'.json')['rows']
    assert len(rows)==2*len(M[m]['clips']) and min(r['edges']for r in rows)>0
    assert {(r['clip'],r['springs']) for r in rows}=={(k,b)for k in M[m]['clips'] for b in [True,False]}
    for r in rows:
        if r['springs']:springs[m,r['clip']]=r
names={}
for row in read('enemy.json'):names.setdefault(row['model'],row['name'])
names.update(dict(doho='도호',gwisae='귀새',dokkaebi='도깨비',jumo='주모',eoksoe='억쇠',elder_v2='촌장',bandit_v2='산적 · 몽둥이',bandit_v2_dagger='산적 · 단검',gwangbu_neok='떠도는 넋',hollin_yeogung_spear='홀린 여창',talisman_master_v2='부적사 계열',dallae='달래',dallae_infected='달래 · 감염',shaman_v2='무당',merchant_v2='상인',gapdol='갑돌',paper_soldier='종이병사',gumiho_y2='구미호 · 전투형',gumiho_y1='구미호 · Y1',gumiho_h2='구미호 · H2',boss_gumiho='구미호 · 사람 탈',town_woodman='나무꾼',town_scholar='선비',town_resident_m='남자 주민',town_resident_f='여자 주민',town_old_f='할머니',town_madam='부인',villager_prelude='서막 주민',yacha='야차',sobok_gwisin='소복귀신',spider='묵은거미'))
aliases=dict(idle='대기',walk='걷기',run='달리기',attack='공격',attack2='공격 2',attack3='공격 3',attack4='공격 4',die='죽기',hit='피격',slam='강타',nose='코 후려치기',pounce='덮치기',pounce_air='덮치기 · 공중',pounce_land='덮치기 · 착지',skill_leap='도약',skill_roll='구르기',skill_whirl='회오리',skill_strike='참격',cast='시전',cast_sky='하늘 시전',cast_ground='바닥 시전',swallow='삼키기',talk='대화',roar='포효',attack_spear='창 찌르기',attack_bow='활쏘기',guard='막기',eat='먹기',kick_spin='돌려차기',skill_thrust='찌르기',jump='뛰기',kneel='무릎 꿇기',mask_swap='탈 교체')
labels={'idle':'대기','walk':'걷기','run':'달리기','attack':'기본 공격','die':'죽기','hit':'피격'}
checks={
 'dueoksini/ slam':(1,'오른주먹이 바닥에 잠김','피해 순간인 1.20초에 오른주먹 표면이 18.83cm, 1.25초에 39.84cm 잠긴다. 손목 쪽까지 잘려 보인다. 야차처럼 타격 시각을 유지하고 주먹 표면과 팔꿈치 궤적을 먼저 맞출 대상이다.'),
 'gaksi_gwisin/ idle':(2,'대기 반복에서 오른팔이 튐','두 번째 사진에서 세 번째로 넘어갈 때 손이 허벅지 옆에서 허리 앞으로 간다. 실제 재생 경계의 오른쪽 아래팔 변화는 77.48°다. 마지막 자세와 처음 자세 사이에 동작을 이어 줄 필요가 있다.'),
 'boss_bulgasari/ nose':(3,'공격 직후 머리와 가슴이 바닥에 잘림','타격은 0.70초다. 0.87초에 가슴 뼈의 영향을 가장 크게 받는 정점이 바닥 아래 60.89cm까지 내려간다. 마지막 두 장에서 머리가 가려진다. 내려치는 힘을 유지하면서 타격 뒤 숙임과 앞발 지지를 점검할 대상이다.'),
 'hollin_mudang/ run':(4,'추격 중 미끄럼과 반복 경계','평지 정속 추격에서 발목 수평 속력은 83.61cm/s다. 마지막 자세에서 첫 자세로 넘어갈 때 팔과 다리가 함께 튄다. 의녀귀·각시귀신의 달리기에도 비슷한 경계가 있다.'),
 'gumiho_y2/ run':(5,'전투형의 발 디딤','실제 전투형에서 추격 중 75.28cm/s다. 옆 방향 성분도 크므로 보폭만 조정하면 남을 수 있다. 교체 전 사람 탈은 전투 추격에서 제외했다.'),
 'gaksi_gwisin/ walk':(6,'추격 때 걷기 배율이 상한에 닿음','기본 추격 2.80u/s가 달리기 전환점 2.87u/s보다 낮다. 걷기 1.8배로 움직여 발목이 73.83cm/s 밀린다. 배율로만 추정한 47.8cm/s보다 크다.'),
 'uinyeogwi/ idle':(7,'대기 반복에서 손 위치가 바뀜','오른쪽 아래팔이 한 틱에 33.92° 돌아 손이 허벅지 옆에서 배 앞으로 튄다. 반복 전후를 우선 비교한다.'),
 'uinyeogwi/ run':(8,'달리기 경계와 발 미끄럼','추격 중 발목 수평 속력 56.52cm/s. 마지막과 첫 자세 사이에서 상체와 발 위치가 변한다.'),
 'spider/ die':(9,'머리와 다리 사이의 검은 삼각형','뒤 세 장에서 머리와 다리 사이가 막처럼 이어져 보인다. 가장 늘어난 변의 양 끝은 머리와 다리 뼈에 걸쳐 있다. 메시 연결과 가중치를 함께 살펴야 한다.'),
 'spider/ attack':(10,'공격 중에도 다리 사이가 이어짐','화면 오른쪽 다리의 검은 면을 확인한다. 사망 동작과 같은 원인인지 추가 확인이 필요하다.'),
 'dueoksini/ attack':(11,'일반 내려찍기의 왼주먹','피해 순간 4.75cm, 직후 0.10초 동안 최대 7.69cm 잠긴다. 강타보다 작고 반대팔에 가린다. 훅은 땅을 찍는 공격에서 제외했다.'),
 'gaksi_gwisin/ run':(12,'달리기 경계의 팔과 발','같은 계열의 다른 둘과 같은 경계 변화가 있다. 일반 추격에는 걷기를 쓰므로 걷기 미끄럼과 분리해서 본다.'),
 'hollin_mudang/ idle':(13,'대기 반복의 허벅지 각도','왼쪽 허벅지가 반복 경계에서 10.75° 변한다. 치마에 가려 화면 영향은 작다.'),
 'dokkaebi/ walk':(14,'걷기 반복에서 팔과 발 위치가 바뀜','현재 직접 연결을 찾지 못한 모델이다. 실제 투입 전에 확인한다.'),
 'paper_soldier/ run':(15,'따라오다 멈출 때 무기 방향 전환','달리기에서 대기로 바뀌는 0.10초 쓸기 1,234°/s로 비교선 1,134°/s를 넘는다. 사진은 단독 달리기이며 전환은 별도 탐침 수치다.'),
 'hollin_yeogung_spear/ run':(16,'여창의 걷기에서 달리기 전환','창 방향 쓸기 최대 1,317°/s, 비교선 798°/s. 추격 중 디딤 15.18cm/s도 기존 허용 15cm/s 부근이다. 강제 전환값과 플레이 빈도를 분리한다.'),
 'yacha/ attack':(17,'야차 보정판 대조','피해 순간 왼손 −0.013cm, 오른손 +0.129cm. 타격부터 0.10초 동안 240Hz 25표본에서 최대 절대 오차 0.217cm로 허용 1.5cm 안에 있다. 검은 야차도 같은 모델을 쓴다.')}
checks={k.replace('/ ','/'):v for k,v in checks.items()}
notes={'jumo/idle':'대기는 talk로 대체된다. 옛 앉은 자세는 기본 대기 결함 수에서 제외했다.','jumo/walk':'발이 뜨지만 이 NPC가 실제로 걷는 구간을 확인해야 한다.','doho/skill_thrust':'원본에서 최저점이 10cm 이상 뜬다. 현재 v5 액티브에서 직접 사용하는 동작인지 구분해야 한다.','gwisae/skill_roll':'낮은 정점의 주 영향 뼈는 머리카락이다. 실제 옷 물리와 구르기 자세를 함께 본다.','doho/skill_leap':'돌진과 도약의 0.36초 착지는 기존 목표에 맞는다. 의도된 공중 구간은 발 뜸으로 집계하지 않았다.','boss_gumiho/walk':'전투 전에 교체되는 몸이다. 전투 중 쫓는 속도는 Y2로 검증했다.'}
mat=[]
for r in mv:
    k,c=r['model'],r['clip']; key=k+'/'+c
    t=defs[k];m=M[k]; d=shots[k][c]
    assert len(d['times'])==5 and (R/'shots'/(k+'__'+c+'.jpg')).exists()
    grade,title,msg=checks.get(key,(999,'',notes.get(key,'')))
    group='연결 미확인' if not t['references'] else '보관' if c in t['held_clips'] else ' · '.join(t['roles'])
    if not msg and group in ('보관','연결 미확인'):msg='현재 정적 연결에서 따로 분류한 자료다. 플레이 결함으로 집계하지 않았다.'
    if not msg and c.startswith('pounce'):msg='덮치기는 의도된 체공과 착지 시차가 있다. 높이는 관찰값이다.'
    if not msg and c in ('die','fall'):msg='사망·쓰러짐 동작의 지면 통과량이다. 실제 처치 연출에서 사용하는 구간을 구분해야 한다.'
    lp=loops.get((k,c)); cloth=springs.get((k,c))
    mat.append(dict(k=k,c=c,m=names.get(k,k),n=aliases.get(c,c),group=group,role=' · '.join(labels[x] for x in r['roles']),src=r['source'],grade=grade,title=title,msg=msg,
            dur=r['length'],count=r['n'],times=[round(v,4) for v in d['times']],loop=r['loop'],angle=round(lp['angle'],2) if lp else None,bone=lp['bone'] if lp else '',jump=round(lp['distance'],2) if lp else None,
            impact=r.get('hit_sec'),min=r['body_min'],max=r['body_max'],footmin=r['foot_min'],footmax=r['foot_max'],st=r['stretch_px'],edge=' / '.join(r['edge']),stTime=r['stretch_t'],cloth=round(cloth['px'],2) if cloth else None,
            joints=r['largest_joint_delta'],joint=r['joint'],keys=r['keys'],tracks=r['tracks'],contact=r.get('contact',{}),pic='shots/'+k+'__'+c+'.jpg'))
mat.sort(key=lambda r:(r['grade'],r['m'],r['k'],r['c']))
save('clips.csv',[['모델','동작','표시명','구분','기본 매핑','출처','길이 초','표본','타격 기준 초','타격 왼손 cm','타격 오른손 cm','몸 최저 cm','몸 최저점의 최대 cm','발 최저 cm','발 최저점의 최대 cm','반복 경계 최대 각도','해당 뼈','경계 위치 변화 최대 cm','단독 변 늘어남 px','실제 옷 물리 px','변의 양 끝 뼈','최대 시각 초','관찰 내용','설명','사진']]+[[r['k'],r['c'],r['m'],r['group'],r['role'],r['src'],r['dur'],r['count'],r['impact'],r['contact'].get('left'),r['contact'].get('right'),r['min'],r['max'],r['footmin'],r['footmax'],r['angle'],r['bone'],r['jump'],r['st'],r['cloth'],r['edge'],r['stTime'],r['title'],r['msg'],r['pic']] for r in mat])

gear=[]
for p in sorted(D.glob('*blend_*.json')):
    k=p.stem.split('blend_',1)[1]
    assert M[k]['weapon_mounted'] and M[k]['weapon']
    for pr in read(p.name)['pairs']:
        a,b=pr['from'],pr['to']
        note='수치 이내' if pr['pass'] else '기준 초과'
        if k=='doho':note='이동 시 칼집 · 참고'
        if k=='plague_miner' and 'run' in (a,b):note='평상시 미사용'
        if k=='bandit_v2' and a=='run' and b=='idle':note='기존 유지 #884'
        if k=='talisman_master_v2' and a=='run' and b=='idle':note='기존 보류 #884'
        gear.append([names.get(k,k),k,aliases[a]+' → '+aliases[b],round(pr['sweep_max'],1),round(pr['limit'],1),'초과' if not pr['pass'] else '이내',note])
gear.sort(key=lambda z:(z[6]!='기준 초과',z[5]!='초과',z[0]))
assert len(gear)==52
save('transitions.csv',[['이름','모델','전환','쓸기 °/s','비교선 °/s','수치','해석']]+gear)
gait=[]
en={r['id']:r['name'] for r in read('enemy.json')}
for r in tab('gait_steady.csv'):
    walk=r['mode']=='walk'
    slip=float(r['slip'])
    gait.append([en.get(r['enemy'],r['enemy']),r['enemy'],r['model'],'걷기' if walk else '추격',r['clip'],'발목' if r['point']=='foot' else '발끝',round(float(r['speed']),3),round(float(r['gallery_slip']),2) if r['gallery_slip'] else '—',round(slip,2),5 if walk else 10])
gait.sort(key=lambda z:(z[8]<=z[9],z[3]!='추격',-z[8]))
assert len(gait)==88
att=[]
for e in read('enemy_values.json'):
    for k in e['models']:
        q=M[k]
        for clip in q['attacks']:
            m=q['clips'][clip]; t=m['length']*m['impact']
            rate=max(q['range'][0],min(q['range'][1],t/max(.001,e['windup']))) if q['fit'] else 1
            att.append([e['enemy'],k,clip,round(e['windup'],4),round(t,4),round(rate,4),round(1000*(t/rate-e['windup']),2),'선딜 맞춤' if q['fit'] else '별도 확인'])
save('windup.csv',[['적','모델','공격 후보','기본 선딜 초','클립상 시점 초','계산 배율','시간표 차이 ms','경로']]+att)
code=[[names.get(r['model'],r['model']),r['model'],' · '.join(M[r['model']]['layers']),'마디 시험' if r['segment'] else str(round(r['swing_cm'],2))+' cm']for r in live['code']]
sheets=read('sprites.json')
assert len(sheets)==39 and sum(x['frames'] for x in sheets)==1641 and all(x['bounds_ok'] for x in sheets)
sp=[[x['type'],x['path'].split('/')[-1],x['frames'],x['unique'],', '.join(map(str,x['empty'])) or '—',len(x['repeats'])] for x in sheets]
sp.sort(key=lambda i:(i[4]=='—',-i[5],i[0]))
cast=[[names.get(x['몸'],x['몸']),x['이름'],x['ID'],x['동작'] or '—',x['판정'],x['비고']] for x in tab('spell_routes.csv')]
cast.sort(key=lambda i:i[4]!='클립 없음')
final=(R/'raw/scenarios_final.log').read_text(encoding='utf8')
tests=re.findall(r'^E2E ([a-z0-9_]+) (PASS|FAIL) \(검사 (\d+).*',final,re.M)
assert 'e2e 합 16/16 PASS' in final and len(tests)==16 and 'SCRIPT ERROR:' not in final
report=dict(clips=mat,gear=gear,gait=gait,code=code,sprites=sp,skills=cast,tests=tests)
site=(R/'scripts/site.html').read_text(encoding='utf8')
(R/'index.html').write_text(site.replace('/*INSERT*/',json.dumps(report,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')
print('검수표 생성',len(mat),'전환 초과',sum(x[5]=='초과'for x in gear),'걷기·추격',len(gait),'기본 시간표',len(att),'테스트',len(tests),'검색 대상',len(cast))
print('별도 집계',Counter(x[-1] for x in gear))
print('Sheet',len(sheets),'GLB',len(source))
