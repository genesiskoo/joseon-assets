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
notes=load("notes.json")
ranks=['일반','하수인','정예','우두머리','네임드','보스']
grades=['유지','우선 교체','다음 보완','선택 보완','추첨 제외']
assert len(areas)==32 and len(pairs)==178 and len(photos)==176 and len(pop)==129
assert set(a['area']for a in areas.values())==set(notes)
assert missing=={'sollbaram_amja_1':['hollin_mudang','wang_geomi'],'uldaesup_0':['lightning_master']}
assert len(set(e for k,e in photos if e!='town'))==64
assert {v['shot'] for v in allrows if 'shot' in v}=={v.stem for v in (D/'img').glob('*.jpg')}
assert all(not (set(x['actors'])-set(areas[x['population']]['roster'])) for x in pop)
assert all(len([r for r in rows(m) if 'shot' in r])==n for m,n in zip(['survey','plus','rare','again'],[142,31,2,9]))
allmd=collections.defaultdict(set)
records=[]
data=[]
for area,(rating,summary,details) in notes.items():
    entries=[]
    used=set()
    for k,a in areas.items():
        if a['area']!=area:continue
        for e,s in (a['roster'].items() if a['roster'] else [('town',dict(name="적 없음",model={},how=[["거점",""]],src=""))]):
            d=photos.get((k,e))
            key=str(a['n'])+':'+e if str(a['n'])+':'+e in details else e
            if key in details:used.add(key)
            p,note=details.get(key,[0,''])
            if not d:
                p=4
                note="고정 사냥꾼과 화적이 두 칸을 쓰고 남은 칸은 흡혈 박쥐나 객귀가 차지한다." if area=='uldaesup' else "1단은 혼 부르는 술사·홀린 사람·여우불로 세 칸이 찬다. 이 적은 2·3단에 실제로 나온다."
            name=s['name']
            how=' · '.join(q[0] for q in s['how'])
            full=' / '.join(q[0]+(" ("+q[1]+")" if q[1] and not q[1].isdigit() else "") for q in s['how'])
            if d and e!='town':
                assert d['loaded'] and d['model'] in s['model'],d
                if d['kind']=="배치":
                    assert any(r['population']==k and r['seed']==d['seed'] and e in r['actors'] for r in pop)
            rank=ranks[d['rank']] if d and e!='town' else ''
            model=d['model'] if d else list(s['model'])[0]
            body=s['model'].get(model,'')
            if body:allmd[body].add(name)
            rec=dict(k=k,e=e,n=name,t=a['label'],r=p,v=note,b=body,h=how,m=model,rank=rank,
            file=d['shot'] if d else '',seed=d['seed'] if d else '',src=d['kind'] if d else '출현 안 함',z=d['zoom'] if d else '',xy=d['center'] if d else [],pos=d['loc'] if d else [])
            entries.append(rec)
            if e!='town':
                records.append([a['title'],a['label'],name,e,grades[p],full,rec['src'],rank,body,model,rec['seed'],str(rec['pos']) if d else '',rec['file']+'.jpg' if d else '',note or summary,s['src']])
    assert used==set(details),(area,used^set(details))
    entries.sort(key=lambda x:([1,2,3,0,4].index(x['r']),x['t'],x['n']))
    data.append(dict(id=area,grade=rating,title=next(a['title'] for a in areas.values() if a['area']==area),summary=summary,items=entries))
assert len(allmd)==27
def sheet(title,lines):
    with (D/title).open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(lines)
sheet('roster.csv',[['지역','층·단','이름','배역 ID','의견','출현 방식','검수 방식','촬영 등급','몸 원본','모델 ID','시드','월드 좌표','사진','검수 근거·지역 맥락','데이터']]+records)
sheet('bodies.csv',[['몸 원본','배역 수','배역','등장 지역']]+[[b,len(names),' · '.join(sorted(names)),' · '.join(a['title'] for a in data if any(x['b']==b and x['file'] for x in a['items']))] for b,names in sorted(allmd.items(),key=lambda p:-len(p[1]))])
sheet('areas.csv',[['지역','판정','출현 조합 수','추첨 제외','검수 의견']]+[[a['title'],grades[a['grade']],sum(bool(x['file']) and x['e']!='town' for x in a['items']),sum(not x['file'] for x in a['items']),a['summary']]for a in data])
print(len(records),collections.Counter(x[4] for x in records),len(allmd),collections.Counter(x[7] for x in records))
print('model IDs',len(set(x[9]for x in records)))
for e in data:
 print(e['title'],len([x for x in e['items'] if x['file'] and x['e']!='town']))
for file in ['survey','plus','rare','again']:
    raw=read(file+'.log') if (D/(file+'.log')).exists() else ''
    if raw:
        assert 'E2E _art1597 PASS' in raw and not any(x in raw for x in ['SCRIPT ERROR:', 'SHADER ERROR:', '\nERROR:'])
payload=json.dumps(data,ensure_ascii=False,separators=(',',':'))
if (D/'viewer.html').exists():(D/'index.html').write_text(read('viewer.html').replace('%%JSON%%',payload),encoding='utf-8')
