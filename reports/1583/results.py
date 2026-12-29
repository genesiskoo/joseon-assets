from pathlib import Path
from PIL import Image
import json, math, csv
import numpy as np
D=Path(__file__).resolve().parent
def load(f):return json.loads(f.read_text(encoding='utf8'))
def a(f):return np.asarray(Image.open(f),dtype=np.float32)
def y(f):return a(f)@np.array([.2126,.7152,.0722])
def rd(x):return round(float(x),1)
def csvout(f,header,rows):
    with (D/f).open('w',encoding='utf-8-sig',newline='') as fd:
        csv.writer(fd).writerows([header]+rows)
pts=load(D/'positions.json')
order='v126 v254 v095 v261 v189 p022 p128 v126g v261g s006 s188 s177 s003 s037 s167 s001 s077 s194 s015 s033 s047 s059 s084 s117 s127 s131 s149 s162 s207 s224'.split()
titles={'v126':'울대숲 · 화적과 객귀','v254':'울대숲 · 숲길 양옆','p022':'못골 들녘 · 길가 대숲','p128':'울대숲 · 객귀 무리','v095':'정령재 · 소나무','v261':'글방골 · 고목','v189':'구름바위 봉 · 여우 무리','s006':'못골 · 흙마당','s003':'못골 · 주막','s001':'못골 · 마을 어귀','s188':'구름바위 봉 · 황톳길','s037':'흑랑 굴 · 1층','s167':'글방골 · 노을','s177':'곳집 굴 · 1층'}
groups={}
srows=[]
vrows=[]
for key,rows in pts.items():
    labels=load(D/'labels.json')
    for (x,z),i,cls in rows:
        label=titles.get(i.rstrip("g"),labels[key])
        info=dict(id=i,title=label,cls='도호' if cls=='doho' else '귀새',seed=key.split('_')[-1],pos=[x,z])
        for group in ['before','after']:
            assert Image.open(D/group/(i+'.jpg')).size==(1280,720)
        if i[0]=='s':
            f=D/'before'/(i+'_on.png')
            c=y(f.with_name(i+'_off.png'))
            b=y(f)
            t=y(D/'after'/f.name)
            cc=y(D/'after'/f.with_name(i+'_off.png').name)
            mask=np.zeros_like(c,dtype=bool)
            mask[167:219,126:213]=True
            mask &= c-b>=10
            assert mask.sum()>50
            lum=[rd(np.median(img[mask])) for img in (c,b,t)]
            percent=[rd(np.mean(img[mask]<=5)*100) for img in (b,t)]
            info.update(lum=lum,values=percent,sample=int(mask.sum()))
            srows.append([i,label,key,x,z,int(mask.sum()),*lum,*percent,round(float(np.mean(abs(cc-c))),3)])
        else:
            seen=load(D/'before'/(i+'.json'))
            seen2=load(D/'after'/(i+'.json'))
            assert [v[1:] for v in seen]==[v[1:] for v in seen2]
            values=[]
            for group in ['before','after']:
                m=a(D/group/(i+'_clear.png'))>0
                n=a(D/group/(i+'_normal.png'))>0
                ratio=rd(100*(m&n).sum()/m.sum())
                vrows.append([i,label,info['cls'],key,x,z,group,int(m.sum()),int((m&n).sum()),ratio])
                values.append(ratio)
            info.update(values=values)
        groups[i]=info
assert set(groups)==set(order)
csvout('그림자.csv',['사진','장소','구간','X','Z','기준 픽셀','바닥 밝기','개선 전 밝기','개선 후 밝기','검정 비율 전 %','검정 비율 후 %','그림자 끈 화면 평균 절대 차'],srows)
csvout('가림.csv',['사진','장소','인물','구간','X','Z','판','수목 숨긴 실루엣','수목 사이 실루엣','보이는 비율 %'],vrows)
data=json.dumps([groups[x] for x in order],ensure_ascii=False,indent=1)
(D/'results.json').write_text(data,encoding='utf8')
(D/'index.html').write_text((D/'viewer.html').read_text(encoding='utf8').replace('/*DATA*/',data),encoding='utf8')
for i in order[:18]:print(i,groups[i]['values'],groups[i].get("lum",""))
