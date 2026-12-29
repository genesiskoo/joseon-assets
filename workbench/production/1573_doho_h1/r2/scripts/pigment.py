"""도호의 비단, 나전, 옻칠, 얼굴을 위한 절차적 UV 색상표. 원화를 샘플링하지 않는다."""
from pathlib import Path
import numpy as np

# x, y, 폭, 높이, 색
RECT={
 'face':(0,0,292,338,'e3b99b'), 'navy':(588,0,436,512,'28283b'),
 'panel':(292,0,296,464,'28293a'),'band':(0,338,292,126,'2d2e40'),
 'red':(0,464,256,336,'862f2b'),'pant':(256,464,332,336,'383234'),
 'hair':(588,512,112,288,'241f24'),'leather':(700,512,128,288,'403536'),
 'silk':(828,512,88,288,'d9c9b9'),'black':(916,512,108,288,'211e24')
}
for i,(key,color) in enumerate(dict(skin='d3aa90',ink='110f16',lip='ba7360',ear='af705c',jade='234a7e',
    brass='97643a',gold='dfb773',coal='252330',iron='5b5360',steel='b8afb1',edge='eee3d8',
    cord='632e24',lining='4a4652',lapel='242941',piping='1b1b2b',wine='542224',
    blue='405983',pearl='96d6f2',sole='584035',brow='38222a',knot='2a232d',stitch='715649',
    glint='fff2d8',indigo='252944',ruff='4b4757',lock='19151b',crimson='a24034',
    charcoal='332e39',weft='494e68',ebony='221e21',honey='ad7950',brim='302b35',
    knuckle='d5a68a',nail='e1b499',crease='955e4b').items()):
    RECT[key]=(128*(i%8),800+44*(i//8),128,44,color)


def uv(name,u,v):
    x,y,w,h,_=RECT[name]
    return ((x+3.5+(w-7)*min(1,max(0,u)))/1024,1-(y+3.5+(h-7)*min(1,max(0,v)))/1024)


def sat(x):
    return np.clip(x,0,1)


def blend(c,t,w):
    c+=(np.asarray(t)-c)*sat(w)[...,None]


def portrait(c,u,v):
    x=(u-.5)*100
    y=129+v*144
    a=np.abs(x)
    def soft(x0,y0,w,h):
        return np.exp(-((a-x0)/w)**2-((y-y0)/h)**2)
    def brush(line,width,x0,x1):
        return sat((width+.34-abs(y-line))/.68)*sat((a-x0+.36)/.72)*sat((x1-a+.36)/.72)
    # 턱면, 빛이 걸리는 광대와 망건 아래 그림자
    blend(c,(151,96,78),.58*sat((a-22)/22)+.43*sat((y-248)/12))
    blend(c,(255,224,199),.55*soft(7,223,25,30))
    blend(c,(214,114,95),.28*soft(26,212,12,6)+.1*soft(3,220,8,7))
    blend(c,(126,75,57),.46*soft(5,210,3.5,10)+.50*soft(1,224,6,1.9))
    blend(c,(247,206,172),.72*soft(1,213,4,10))
    blend(c,(255,241,218),.94*soft(1,220,2.6,1.1)+.63*soft(0,211,1.2,8))
    blend(c,(68,36,32),.84*soft(4.7,223.3,2,1)+.60*soft(1,224.6,2,.6))
    blend(c,(101,52,42),.22*soft(15,199,18,12))
    t=(a-8.1)/22
    curve=np.maximum(4*t*(1-t),0)
    middle=201.4-3.1*t-.42*np.sign(x)
    top=middle-2.60*curve
    low=middle+2.16*curve
    blend(c,(79,44,44),brush(top-2.4,.29+.15*curve,8,30)*.84)
    blend(c,(85,51,43),.20*soft(20,205,10,3))
    blend(c,(148,81,70),brush(low+2.75,.30,13,27)*.43)
    mask=sat((y-top)*3)*sat((low-y)*3)*sat(curve*30)
    blend(c,(235,216,201),mask)
    radius=np.hypot(a-17.8,y-198.3)
    blend(c,(34,26,29),mask*sat((4.24-radius)*3))
    blend(c,(155,94,48),mask*soft(18,201.3,3,1.35))
    blend(c,(14,14,19),mask*sat((2.55-radius)*2))
    blend(c,(255,248,218),mask*np.exp(-((x+.9-np.sign(x)*17.9)/.71)**2-((y-199.2)/.65)**2))
    blend(c,(88,53,49),brush(low,.28+.2*curve,9,29))
    blend(c,(39,27,29),brush(top,.35+.78*curve,7,30)+brush(198.25-.48*(a-29)-.4*np.sign(x),.66,26,32.2))
    blend(c,(39,27,29),brush(198-.89*(a-30),.27,28,31.5))
    blend(c,(255,221,191),.72*brush(low+1.3,.48,12,28))
    arch=193.3-.405*(a-6)+.021*np.maximum(0,a-21)**2-1.45*np.sign(x)
    blend(c,(46,31,30),brush(arch,.23+1.72*sat((34-a)/11)*sat((a-4)/6),5,34))
    blend(c,(97,62,48),.62*brush(arch-1.4,.24,8,24))
    # 한쪽 입꼬리만 들어올린다.
    line=235.2-.0074*a*a-.058*x+.34*np.exp(-(a/2.4)**2)
    blend(c,(178,92,79),.57*soft(0,235,12,2.8))
    blend(c,(133,72,61),.42*soft(0,240,6,1.4))
    blend(c,(243,165,141),soft(1,237.0,7,1.4))
    blend(c,(255,224,193),.9*soft(1,237.7,4,.62))
    blend(c,(70,39,38),brush(line,.45+.29*sat((15-a)/8),0,14.2)+.74*np.exp(-((a-13.6)/1.25)**2-((y-line)/1.1)**2))
    blend(c,(82,51,46),.18*sat((218-y)/21)+.21*sat((200-y)/14))


# 게임용 소매의 단면. 조형과 UV 모두 같은 좌표를 참조한다.
SLEEVE=[(80,349,46,52),(114,351,60,64),(146,355,60,64),(169,361,57,60),
        (190,368,53,54),(205,376,58,52),(218,386,70,55),(229,395,66,50),
        (242,402,83,54),(257,411,89,52),(273,419,103,55),(291,428,107,52),
        (308,437,118,51),(326,440,122,51),(343,440,122,48)]
LINES=[(-1.18,394,9,10,208,52),(-.91,427,14,13,233,67),(-.53,461,12,13,239,87),
       (-.22,481,9,14,283,75),(-.33,518,15,15,307,52),(.47,349,8,12,210,39),
       (-.75,395,9,9,270,51),(-.84,480,9,9,311,44)]

def sleeve_shading(c,u,v):
    # 3D 소매에서의 겨드랑이와 팔꿈치 사이 거리로 골의 위치를 구한다.
    a=(u-.5)*2*np.pi
    k=v*(len(SLEEVE)-1)
    x,y,w,r=[np.interp(k,range(len(SLEEVE)),row) for row in zip(*SLEEVE)]
    yy=y+w*np.sin(a)
    flank=(np.abs(np.cos(a))**.86)*sat((x-127)/49)*sat((352-x)/37)
    p=np.zeros_like(u)
    for slope,intercept,rise,thick,cx,span in LINES:
        q=(yy-intercept-slope*(x-185)-6*np.sin(x*.044))/thick
        p+=np.exp(-((x-cx)/span)**2)*(.24*np.exp(-((q+.98)/.92)**2)-
              .352*np.exp(-((q-.03)/.72)**2)+.081*np.exp(-((q-1.17)/.95)**2))
    drape=1-.38*sat((np.sin(a)+.02)*1.4)*np.exp(-((v-.29)/.21)**2)
    c*=(drape*(1+p*flank))[...,None]

def generate(size=1024):
    from PIL import Image
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng(1573)
    for name,(x,y,w,h,col) in RECT.items():
        if name=='face':
            img=np.zeros((size,size,3),dtype=np.uint8)
        k=size//1024
        v,u=np.indices((h*k,w*k),dtype=np.float32)
        u=((u+.5)/k-3.5)/(w-7)
        v=((v+.5)/k-3.5)/(h-7)
        rgb=np.broadcast_to(list(bytes.fromhex(col)),(*u.shape,3)).astype(np.float32).copy()
        def grain(x,y):
            return map_coordinates(rng.normal(size=(y,x)).astype(np.float32),(v*y,u*x),order=1,mode='grid-wrap')
        tint=.038*grain(12,22)+.033*grain(55,76)+.036*grain(w,h)
        border=np.minimum.reduce([u,v,1-u,1-v])
        if name=='face':
            portrait(rgb,u,v)
            tint*=.066
        elif name in ('navy','red','panel','band','pant','lapel','silk','indigo'):
            # 연꽃잎과 물결이 이어지는 작은 직조 문양
            X=u*w/(48 if name=='navy' else 40)
            Y=v*h/43
            xx=(X+np.floor(Y)*.5)%1-.5
            yy=Y%1-.5
            r=np.hypot(xx,yy)
            theta=np.arctan2(yy,xx)
            rose=r-(.215+.19*np.cos(theta*4))
            bud=r-(.18+.136*np.sin(theta*4))
            line=np.minimum.reduce([abs(rose),abs(bud),abs(r-.078),abs(r-.038)])
            leaf=np.exp(-(line/.012)**2)
            if name!='silk':
                # 가는 마름모와 풀잎 선, 양방향 올결
                diag=np.minimum(abs((X+Y+.12*np.sin(6*Y))%1-.5),abs((X-Y)%1-.5))
                weft=.039*np.sin(w*u*2.2+2*np.sin(24*v))+.012*np.cos(h*v*2.7)
                tint+=(.23*leaf+.105*np.exp(-(diag/.016)**2)+weft)*(.47 if name=='pant' else 1)
            edge=np.minimum(v,1-v)
            tint-=.36*np.exp(-(border/.009)**2)+.18*np.exp(-(edge/.058)**2)
            tint+=.144*np.exp(-((border-.015)/.004)**2)
            tint+=.018*np.cos((w*u+h*v)*2.2)
            p=23*u+2*np.sin(4*v+3*u)+.21*grain(12,10)
            if name=='pant':
                p+=12*np.sin(v*3)+v*9
                # 장화 위에서 눌린 천은 짧고 비스듬한 접힘이 반복된다.
                for cu,cv,du,dv,g,tilt in [(.36,.44,.16,.021,.31,-.69),(.65,.52,.10,.022,.27,.62),
                           (.47,.71,.18,.027,.28,.43),(.39,.81,.13,.023,.4,-.78),
                           (.57,.77,.118,.018,.35,.8),(.38,.64,.118,.024,.32,-.27),(.75,.7,.16,.022,.35,.42)]:
                    dist=u-cu
                    q=(v-cv-tilt*dist+dist**2*1.1)/dv
                    tint+=g*np.exp(-(dist/du)**2)*(.5*np.exp(-((q+1.1)/1.35)**2)-np.exp(-(q/.77)**2))
            if name=='navy':
                for j in range(7):
                    t=u-(.11+j*.14)
                    z=(v-.26-.076*j-.16*np.sin(u*6.3+1.6*j)-.074*np.cos(u*17-2*j))/.027
                    tint+=.28*np.exp(-(t/.165)**2)*(.54*np.exp(-((z+1.3)/1.2)**2)-np.exp(-z*z))
            tint+=.079*np.cos(p)-.14*sat((np.sin(p*1.2)-.67)*3)
            if name=='silk':tint*=.45
        elif name in ('leather','black','hair','lock','brim'):
            tint+=.068*grain(66,8)+.04*grain(120,14)
            tint+=.071*np.cos(u*133+np.sin(6*v)*.6)
            tint+=.17*np.exp(-((v-.39+.04*np.sin(12*u))/.083)**2)
            if name=='leather':
                tint=.064*grain(9,14)+.048*grain(50,63)+.064*grain(w,h)
                glaze=grain(19,12)
                tint+=.19*sat((glaze-.11)*1.8)
                for j in range(18):
                    cu,cv=rng.uniform(.06,.98),rng.uniform(.075,.94)
                    dist=u-cu
                    e=(v-cv+dist*rng.uniform(-.38,.38)+.015*np.sin(31*dist+cv*6))/.006
                    tint+=.25*np.exp(-(dist/.17)**2)*(.86*np.exp(-((e+.95)/.81)**2)-np.exp(-e*e))
                tint+=.06*np.cos(29*u+v*3)+.21*np.exp(-((border-.021)/.008)**2)
            if name=='black':tint+=.2*np.cos(2*np.pi*44*u)**18
        elif name=='jade':
            tint+=.41*np.cos(6.28*(u-.5))-.58*(v-.37)
            blend(rgb,(195,239,255),np.exp(-((u-.44)/.04)**2-((v-.28)/.08)**2))
        elif name=='knuckle':
            q=np.abs(2*u-1)
            tint=.014*grain(41,22)-.14*q*q-.14*sat((v-.90)*10)
            blend(rgb,(178,100,75),.16*np.exp(-((v-.55)/.146)**2))
        elif name=='nail':
            tint=.018*grain(30,9)+.049*np.sin(u*np.pi)-.063*np.cos(v*np.pi)
        elif name=='skin':
            tint=tint*.21-.26*sat((.5-v)*2)-.15*np.abs(u-.5)
        elif name in ('gold','brass','honey','edge','iron','steel'):
            tint+=.22*np.sin(21*u+2*v)+.22*np.cos(4*v)+.35*np.exp(-((v-.44)/.081)**2)
        if name=='leather':
            tint+=.057*grain(85,168)+.05*grain(60,17)
            # 발이 꺾이는 두 줄의 얇은 가죽 접힘과 낡아 밝아진 융기부
            for j in range(5):
                q=(v-.438-.056*j+.027*np.cos(15*u+j*.46)+.012*np.sin(39*u+2.4*j))/.012
                tint+=np.exp(-((u-.51)/.27)**2)*(.28*np.exp(-((q+1)/.82)**2)-.31*np.exp(-q*q))
            tint+=.23*np.exp(-((v-.897)/.137)**2)*sat((grain(46,65)+.76)*1.2)
        if size==1024:
            if name=='navy':
                sleeve_shading(rgb,u,v)
                rgb*=1.125
                tint*=.57
            if name in ('skin','knuckle','nail','silk','pearl','glint'):rgb*=.933
            if name=='face': rgb*=.977
        rgb*=1+tint[...,None]
        img[y*k:(y+h)*k,x*k:(x+w)*k]=np.uint8(np.clip(rgb,0,255))
    target=Path(__file__).resolve().parents[1]/'export'/f'Ink_{size}.png'
    target.parent.mkdir(exist_ok=True)
    Image.fromarray(img).save(target)
    print(target)

def roughness():
    from PIL import Image
    rng=np.random.default_rng(157302)
    data=np.zeros((512,512,3),np.uint8)
    data[:]=[255,204,0]
    for name,(x,y,w,h,col) in RECT.items():
        x,y,w,h=x//2,y//2,w//2,h//2
        v,u=np.indices((h,w))
        tile=data[y:y+h,x:x+w]
        def finish(mean,grain,metal=0):
            tile[:,:,1]=np.uint8(np.clip(mean+grain*rng.standard_normal((h,w)),44,248))
            tile[:,:,2]=metal
        if name=='leather':
            # 부츠 앞쪽은 광택을 내고 주름 안쪽은 무광을 남긴다.
            finish(121-31*np.exp(-((v/h-.815)/.13)**2)+9*np.cos(v*.55+np.sin(u*.18)*3.7),11)
        elif name in ('gold','honey','brass','iron','steel','edge'): finish(98,8,155)
        elif name in ('glint','jade','pearl'):finish(65,1,29)
        elif name in ('brim','hair','lock','black'):finish(147,6)
        elif name in ('face','skin','knuckle','nail'):finish(163 if name!='nail' else 115,2)
        elif name in ('silk','panel','band','lapel','navy'):finish(199,5)
        elif name in ('ebony','sole','coal'):finish(139,4)
    target=Path(__file__).resolve().parents[1]/'export'/'Finish_512.png'
    Image.fromarray(data).save(target)
    print(target)

if __name__=='__main__':
    generate(1024)
    generate(2048)
    roughness()
