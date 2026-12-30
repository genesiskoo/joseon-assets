import json,sys,collections,csv,os
from pathlib import Path
D=Path(__file__).resolve().parent
def read(p):return (D/p).read_text(encoding="utf-8-sig")
def load(p):return json.loads(read(p))
def save(p,data): (D/p).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
def rows(mode):return [json.loads(x) for x in read(mode+'.jsonl').splitlines() if x.strip()]
base=rows('survey')
areas={v['map']:v for v in base if 'map' in v}
allrows=[r for name in ['survey','plus','rare','tail','again','stage','last','under','spots'] if (D/(name+'.jsonl')).exists() for r in rows(name)]
photos={(v['mapkey'],v['id']):v for v in allrows if 'shot' in v}
pop=[v for v in allrows if 'population' in v]
pairs={(k,e):v for k,a in areas.items() for e,v in a['roster'].items()}
partial={k: [e for e in a['roster'] if (k,e) not in photos] for k,a in areas.items()}
missing={k:t for k,t in partial.items() if t}
src={r['shot'] for r in allrows if 'shot' in r}
assert len(src)==184 and all((D/'img'/(s+'.jpg')).exists() for s in src)
assert len({(r['population'],r['seed'])for r in pop})==120
assert len(set(r['seed'] for r in pop))==25
assert len({r['area'] for r in areas.values()})==18
assert set(r['id'] for r in photos.values())-{'town'}==set(e for k,e in pairs)
eligible=sum(h[0] in ('무리 후보','편성 고정','역할','파수 후보') for s in pairs.values() for h in s['how'])
assert eligible==153
assert all(x['loaded']for x in photos.values() if x['id']!='town')
assert len(set(s['shot']for s in photos.values()))==176
with (D/'roster.csv').open(encoding='utf-8-sig') as f:
 result=list(csv.DictReader(f))
 assert len(result)==178
 assert collections.Counter(s['의견'] for s in result)=={'우선 교체':9,'다음 보완':23,'선택 보완':3,'유지':140,'추첨 제외':3}
data=load('rolls.json')
absent={(k,e) for k,e in pairs if pairs[k,e]['how'][0][0] in ('파수 후보','무리 후보','편성 고정') and not any(e in g for g in data[k].values())}
assert absent==set(pairs)-set(photos)
lines=['f6a96984d  ·  Godot 4.7.2  ·  1280×720  ·  2026-12-30','지역 18 / 마을 1 + 필드 9 + 던전 8(22층)','총 32구간 / 전투 구간 31 × 시드 160 = 편성 확인 4960건','적 64종 / 표 및 특수 출현 중복 제거 178조합 / 추첨 제외 3 / 출현 가능한 175조합 모두 모델 확인','촬영 구간과 시드 조합 120 / 불러오기 129회 / 사진 184장 중 8장 구도 교체 / 대표 176장(마을 1장 포함)','']
for m,n in [('survey',285),('plus',63),('rare',5),('again',19)]:
 rr=rows(m)
 log=read('runs.txt').split('['+m+']')[1].split('[')[0]
 assert 'E2E _art1597 PASS (검사 %d)'%n in log and 'E2E SUMMARY: 1/1 PASS' in log
 assert 2*sum("shot" in r for r in rr)+1==n
 lines.append(m+' · 불러오기 '+str(sum("population" in r for r in rr))+'회 · 사진 '+str(sum("shot"in r for r in rr))+'장 · E2E _art1597 PASS (검사 '+str(n)+')')
lines+=['','시드 1, 23 최초 일반·의뢰 배치 합계. 설화 강제 재현과 전투 중 추가 소환 제외.']
for area,floors,ids,expect in [('gwana_ok',[1,2],['hwajeok','changgwi','beom_apjabi'],(100,149)),('gotjip_gul',[3],['beom_apjabi','changgwi'],(6,39)),('hyeongung',[2],['soemeogi_elder'],(2,70)),('sollbaram_amja',[3],['soemeogi_elder'],(2,41)),('kkotmudeom',[0],['hwajeok'],(50,97)),('beomgul',[1,2],['hwajeok'],(32,68))]:
 c=collections.Counter()
 for r in base:
  if r.get('population') in [area+'_'+str(f)for f in floors]: c.update({i:sum(d.values())for i,d in r['actors'].items()})
 assert (sum(c[x]for x in ids),sum(c.values()))==expect
 lines.append(area+' '+str(floors)+' · '+' + '.join(i+' '+str(c[i])for i in ids)+' = %d/%d'%expect)
print('\n'.join(lines))
(D/'checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')