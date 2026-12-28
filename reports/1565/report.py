"""#1565 최종 검수표. 로컬에 있는 1563 기준판·1565 재생 데이터만 읽는다."""
import csv
import json
import hashlib
import re
from pathlib import Path

R = Path(__file__).resolve().parent
B = R.parent / '1563'
F = R / 'final'
def load(path):
    return json.loads(path.read_text(encoding='utf8'))
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as inp:
        return list(csv.DictReader(inp))
def write(name, header, body):
    with (R/name).open('w', encoding='utf-8-sig', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(body)
def clips(src):
    return {(c['model'],c['clip']):c for c in load(src/'data/measurements.json')}
def loops(src):
    return {(c['model'],c['clip']):c['ticks'][c['cross']] for c in load(src/'data/live.json')['loops']}
def gait(src):
    return {(c['model'],c['mode'],c['enemy']):c for c in rows(src/'data/gait_steady.csv')}
a,b = clips(B),clips(F)
la,lb = loops(B),loops(F)
ga,gb = gait(B),gait(R/'gait')
assert len(a)==455 and a.keys()==b.keys() and len(lb)==154 and la.keys()==lb.keys()
assert len(ga)==88 and ga.keys()==gb.keys()
for k in gb:
    assert ga[k]['speed']==gb[k]['speed'] and float(gb[k]['slip']) <= (5 if k[1]=='walk' else 10)
table=[]
for k in sorted(gb):
    table.append([*k,ga[k]['clip'],gb[k]['clip'],gb[k]['speed'],ga[k]['slip'],gb[k]['slip'],5 if k[1]=='walk' else 10])
write('gait.csv',['모델','상태','적','기존 동작','보정 동작','이동 속도','기존 cm/s','보정 cm/s','기준 cm/s'],table)
names = dict(dueoksini='두억시니',boss_bulgasari='불가사리',spider='묵은거미',gaksi_gwisin='각시귀신',uinyeogwi='의녀귀',hollin_mudang='홀린 무녀',gumiho_y2='구미호 · 전투형',dallae_infected='감염된 달래',hollin_yeogung_spear='홀린 여창',hollin_yeogung='홀린 여궁',gwisae='귀새',paper_soldier='종이병사',bandit_v2='산적 · 몽둥이',bandit_v2_dagger='산적 · 단검',talisman_master_v2='부적사',dokkaebi='도깨비 · 보관')
actions=dict(attack='공격',slam='강타',idle='대기',walk='걷기',run='달리기',die='사망',nose='코 공격',cast='공용 부적')
data=[]
changed=[]
for path in sorted((F/'data').glob('*.model.json')):
    key=path.name.split('.')[0]
    fm=load(path)
    bm=load(B/'data'/path.name)
    assert not fm['problems'] and not fm.get('unweighted') and fm['clips'].keys()==bm['clips'].keys()
    if not fm['clips']:continue
    files=[(p/'data'/(key+'.bin')).read_bytes() for p in (B,F)]
    for clip,props in fm['clips'].items():
        k=key,clip
        old,new=a[k],b[k]
        assert not props['bad_targets'] and not props['invalid'] and not props['empty_tracks'] and props['keys']
        assert old['impact_frac']==new['impact_frac'] and old['length']==new['length']
        assert new['stretch_px'] <= old['stretch_px']*1.05 + .001, k
        def bytes_for(model,blob):
            c=model['clips'][clip]
            start=c['offset']
            return blob[start:start+c['samples']*len(model['names'])*48]
        same=bytes_for(bm,files[0])==bytes_for(fm,files[1])
        if not same or key=='spider':changed.append(k)
        data.append([key,clip,'동일' if same else '보정', '가중치 보정' if key=='spider' else '',new['length'],new.get('hit_sec',''),new['n'],
          old['stretch_px'],new['stretch_px'],old['body_min'],new['body_min'],old['foot_min'],new['foot_min'],
          *[round(lp[k]['angle'],3) if k in lp else '' for lp in (la,lb)]])
write('compare.csv',['모델','동작','뼈 표본','스킨','길이 초','타격 초','표본','기존 늘어남 px','보정 늘어남 px','기존 몸 cm','보정 몸 cm','기존 발 cm','보정 발 cm','기존 경계 °','보정 경계 °'],data)
tests = re.findall(r'^E2E (\w+) PASS \(검사 (\d+)\)', (R/'regression.log').read_text(encoding='utf8'), re.M)
assert len(tests)==24 and len(set(t[0] for t in tests))==24 and '전부 PASS' in (R/'regression.log').read_text(encoding='utf8')
assert len(changed)==25 and len(list((F/'data').glob('*.model.json')))==61
story=load(R/'after/data/storyboard.json')
before=load(R/'before/data/storyboard.json')
cards=[]
def show(m,c,desc,vals,unit,note,frame,src,times,group,gear=False):
    for s in src:assert (R/s).is_file(),s
    cards.append(dict(m=names[m],c=c,desc=desc,vals=vals,unit=unit,note=note,frame=frame,src=src,times=times,group=group,gear=gear))
for m,cc in story.items():
    for c,x in cc.items():
        assert x==before[m][c]
        k=m,c
        old,new=a[k],b[k]
        group='공격·변형'
        ts=x['times']
        hit=len(ts)//2
        if m=='dueoksini':
            side='right' if c=='slam' else 'left'
            desc='타격 뒤 0.10초간 주먹 높이 최대 오차'
            vals=[obj['hold'][side] for obj in [old,new]]
            unit='cm'
            hit=min(range(len(ts)), key=lambda i:abs(ts[i]-new['hit_sec']))
            note=('오른주먹' if side=='right' else '왼주먹')+'이 %.2f초에 닿는다. 발을 바닥에 맞춘 뒤 팔꿈치가 그리는 호와 손목 높이를 조절했다.'%new['hit_sec']
        elif m=='boss_bulgasari':
            desc='동작 중 몸이 바닥에 잠긴 최대 깊이'
            vals=[abs(r['body_min']) for r in [old,new]]
            unit='cm'
            hit=32
            note='코를 내려치는 0.70초를 유지했다. 앞발로 몸을 지탱해 타격 뒤 머리가 잘려 보이던 구간을 줄였다.'
        elif m=='spider':
            desc='가장 많이 늘어난 메시 변'
            vals=[r['stretch_px'] for r in [old,new]]
            unit='px'
            hit=min(len(ts)-1,old['stretch_frame'])
            note='머리와 앞다리 사이에 생기던 검은 막을 줄였다. 여섯 동작의 뼈와 시간표는 유지하고 정점이 따라가는 뼈의 비중만 조정했다.'
        elif m=='hollin_yeogung_spear' and c=='walk':
            group='걷기·추격'
            desc='걷는 동안 창끝의 최저 높이'
            vals=[-27.52,4.82]
            unit='cm'
            note='63프레임 중 창끝이 지면을 뚫은 프레임이 19개에서 0개로 줄었다. 손목만 바꾸고 창 손잡이와 찌르기 자세는 유지했다.'
            hit=ts.index(50/60)
        elif c=='idle' or m=='dokkaebi':
            group='반복'
            desc='반복 경계를 넘는 한 프레임의 최대 관절 회전'
            vals=[r[k]['angle'] for r in [la,lb]]
            unit='°'
            note='가운데 눈금의 바로 전과 다음 자세를 비교한다. '+('보관 모델만 보정했으며 게임 배치는 그대로다.' if m=='dokkaebi' else '반복을 시작할 때 팔과 다리가 갑자기 바뀌지 않게 이었다.')
        else:
            group='걷기·추격'
            mode='walk' if c=='walk' else 'chase'
            entry=next(q for q in ga if q[:2]==(m,mode))
            vals=[float(r[entry]['slip']) for r in (ga,gb)]
            desc=('걷기' if c=='walk' else '추격')+' 중 디딘 발의 미끄럼'
            unit='cm/s'
            note='사진은 같은 시각의 단독 동작이다. 수치는 평지에서 %.2f u/s로 이동한 별도 시험 결과로, 시작 1초를 제외했다.'%float(gb[entry]['speed'])
            if m=='gaksi_gwisin' and c=='run':note+=' 추격은 기존 걷기에서 달리기로 전환했다.'
        show(m,"평타" if m=="dueoksini" and c=="attack" else actions[c],desc,vals,unit,note,hit,[v+'/shots/'+m+'__'+c+'.jpg' for v in ('before','after')],ts,group)
t=rows(R/'weapon/all52.csv')
assert len(t)==52 and sum(float(x['이후 °/s']) > float(x['비교선 °/s']) for x in t)==6
for row in t:
    if '보정' not in row['판정']:continue
    m=row['모델']
    f,z=row['전환'].split('>')
    line=float(row['비교선 °/s'])
    dense=float(row['이후 60Hz 진입 °/s'])
    assert dense<=line
    show(m,actions[f]+' → '+actions[z],'전환 중 0.10초간 최대 회전 속도',[float(row['이전 °/s']),float(row['이후 °/s'])],'°/s',
        '표는 0.05초 간격으로 전환을 시작한 결과다. 매 프레임에서 전환한 추가 검사도 %.1f°/s로 기준 %.1f°/s 안이다.'%(dense,line),2,['weapon/shots/'+m+'__'+f+'_'+z+'.jpg'],[i/60 for i in [0,2,4,6,10]],'무기 전환',True)
show('gwisae','공용 부적','귀환부와 가방 벽력부의 시전 자세',['생략','상체 투척'],'','판정은 즉시 처리하고 이동을 잠그지 않는다. 전신 기술과 겹치면 전신 기술의 자세를 우선한다.',2,['weapon/shots/gwisae__idle_cast.jpg'],[i/60 for i in [1,5,9,14,20]],'공용 부적',True)
assert len(cards)==34
assert len(data)==455 and sum(int(r[6]) for r in data)==76779
summary=dict(clips=len(data),changed=changed,poses=sum(int(r[6]) for r in data),tests=tests)
(R/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
html=(R/'template.html').read_text(encoding='utf8')
(R/'index.html').write_text(html.replace('/*DATA*/',json.dumps(cards,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('검증',len(cards),'동작',len(data),'변경',len(changed),'시나리오',len(tests),'검사',sum(int(i[1])for i in tests))
