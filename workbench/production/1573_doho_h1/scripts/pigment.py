"""도호의 비단, 나전, 옻칠, 얼굴을 위한 절차적 UV 색상표. 원화를 샘플링하지 않는다."""
from pathlib import Path
import numpy as np

# x, y, 폭, 높이, 색
RECT={
 'face':(0,0,292,338,'e3b99b'), 'navy':(588,0,436,512,'292b41'),
 'panel':(292,0,296,464,'292b41'),'band':(0,338,292,126,'2e3046'),
 'red':(0,464,256,336,'862f2b'),'pant':(256,464,332,336,'383135'),
 'hair':(588,512,112,288,'241f24'),'leather':(700,512,128,288,'392e2b'),
 'silk':(828,512,88,288,'d9c9b9'),'black':(916,512,108,288,'211e24')
}
for i,(key,color) in enumerate(dict(skin='d3aa90',ink='110f16',lip='ba7360',ear='af705c',jade='234a7e',
    brass='97643a',gold='dfb773',coal='252330',iron='5b5360',steel='b8afb1',edge='eee3d8',
    cord='632e24',lining='4a4652',lapel='242941',piping='1b1b2b',wine='542224',
    blue='405983',pearl='96d6f2',sole='584035',brow='38222a',knot='2a232d',stitch='715649',
    glint='fff2d8',indigo='252944',ruff='4b4757',lock='19151b',crimson='a24034',
    charcoal='332e39',weft='494e68',ebony='221e21',honey='ad7950',brim='302b35').items()):
    RECT[key]=(128*(i%8),800+56*(i//8),128,56,color)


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
            X=u*w/(67 if name=='navy' else 53)
            Y=v*h/65
            xx=(X+np.floor(Y)*.5)%1-.5
            yy=Y%1-.5
            r=np.hypot(xx,yy)
            theta=np.arctan2(yy,xx)
            rose=r-(.215+.19*np.cos(theta*4))
            bud=r-(.18+.136*np.sin(theta*4))
            line=np.minimum.reduce([abs(rose),abs(bud),abs(r-.078),abs(r-.038)])
            leaf=np.exp(-(line/.012)**2)
            if name!='silk':
                tint+=(.31*leaf+.035*np.cos(np.pi*4*X+np.sin(19*Y)))*(.77 if name=='pant' else 1)
            edge=np.minimum(v,1-v)
            tint-=.36*np.exp(-(border/.009)**2)+.18*np.exp(-(edge/.058)**2)
            tint+=.144*np.exp(-((border-.015)/.004)**2)
            tint+=.018*np.cos((w*u+h*v)*2.2)
            p=23*u+2*np.sin(4*v+3*u)+.21*grain(12,10)
            if name=='pant': p+=12*np.sin(v*3)+v*9
            tint+=.079*np.cos(p)-.14*sat((np.sin(p*1.2)-.67)*3)
            if name=='silk':tint*=.45
        elif name in ('leather','black','hair','lock','brim'):
            tint+=.068*grain(66,8)+.04*grain(120,14)
            tint+=.071*np.cos(u*133+np.sin(6*v)*.6)
            tint+=.17*np.exp(-((v-.39+.04*np.sin(12*u))/.083)**2)
            if name=='leather':
                tint+=.22*np.exp(-((v-.79+.056*np.sin(31*u+v*6))/.007)**2)+.18*grain(11,15)
            if name=='black':tint+=.2*np.cos(2*np.pi*44*u)**18
        elif name=='jade':
            tint+=.41*np.cos(6.28*(u-.5))-.58*(v-.37)
            blend(rgb,(195,239,255),np.exp(-((u-.44)/.04)**2-((v-.28)/.08)**2))
        elif name=='skin':
            tint=tint*.21-.26*sat((.5-v)*2)-.15*np.abs(u-.5)
        elif name in ('gold','brass','honey','edge','iron','steel'):
            tint+=.22*np.sin(21*u+2*v)+.22*np.cos(4*v)+.35*np.exp(-((v-.44)/.081)**2)
        rgb*=1+tint[...,None]
        img[y*k:(y+h)*k,x*k:(x+w)*k]=np.uint8(np.clip(rgb,0,255))
    target=Path(__file__).resolve().parents[1]/'export'/f'Ink_{size}.png'
    target.parent.mkdir(exist_ok=True)
    Image.fromarray(img).save(target)
    print(target)

if __name__=='__main__':
    generate(1024)
    generate(2048)
