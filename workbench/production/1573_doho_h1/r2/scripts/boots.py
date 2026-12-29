"""가죽신의 발목과 발등, 굽과 밑창, 엮은 끈. 좌우 발을 각기 다른 축으로 돌린다."""
from workshop import *


def boot(m,s,side,skin,center):
    H=m.hero
    m.group('Boot · '+side,skin)
    angle=s*((.33 if s>0 else .89) if H else .38)
    def local(p):
        x,y,z=p
        a,b=center(y)
        return V([a+x*cos(angle)+z*sin(angle),y,b+z*cos(angle)-x*sin(angle)])
    def signpow(x,power):return math.copysign(abs(x)**power,x)
    # 각 단 높이, 반폭, 뒤꿈치, 앞코. 발목에는 겹가죽의 접힌 골이 들어간다.
    form=V([(1197,42,-44,44),(1203,46,-47,46),(1215,44,-47,45),
         (1235,40,-46,43),(1261,38,-44,40),(1288,34,-41,37),
         (1304,32,-39,35),(1311,34,-39,38),(1318,31,-38,34),
         (1326,34,-40,39),(1331,35,-41,40),(1337,32,-40,37),
         (1345,35,-42,46),(1351,36,-43,49),(1356,34,-44,46),
         (1363,35,-46,59),(1372,34,-47,79),(1379,35,-49,98),
         (1385,36,-50,111),(1389,37,-51,123),(1393,37,-51,134),
         (1398,38,-51,146),(1405,39,-51,150),(1411,39,-51,150),
         (1418,38,-51,149),(1423,38,-51,148)])
    def point(a,y,w,back,front,offset=0):
        sa,ca=sin(a),cos(a)
        foot=unit((y-1343)/59)
        # 새끼발가락 쪽은 짧게, 엄지 쪽은 길게. 허리 밑은 오목하고 앞볼만 넉넉하다.
        z=(back+front)*.5+(front-back)*.5*signpow(ca,1-.28*foot)
        fac=1+foot*(.12*unit((z-39)/42)-.13*unit(1-abs(z-31)/42))
        x=w*signpow(sa,1-.24*foot)*fac*(1-.068*unit(1-abs(y-1269)/89))
        x-=s*foot*(unit((z-66)/85)**2)*4
        z-=s*foot*unit((z-40)/78)*sa*4
        # 복사뼈 앞 가죽이 접히는 방향과 직교하는 잔주름
        flex=unit(1-abs(y-1333)/53)
        shaft=unit((1362-y)/45)
        wave=(cos(a*4+y/51)*1.2+.64*cos(a*7-y/27))*shaft
        wave+=flex*(1.6*cos(a*3+y*.22)+1.2*sin(a*6-y*.175))
        x+=sa*(wave+offset)
        z+=ca*(wave+offset)
        y+=flex*(5.6*sin(a*2+.5*s+y/13)+2.8*sin(4*a+1.2*s+y/9))
        y+=shaft*2.2*sin(3*a+s)
        y+=unit((y-1373)/44)*(5*unit((z-29)/64)-8*unit((z-116)/38)**2)
        y-=unit((y-1397)/27)*6*unit(1-abs(z-22)/39)**2
        return local((x,y,z))
    def p(a,y,lift=0):
        w,b,f=(np.interp(y,form[:,0],form[:,j]) for j in [1,2,3])
        return point(a,y,w,b,f,lift)
    def ring(row,n,lift=0):
        return [point(T*(j/n-.5),*row,lift) for j in range(n)]
    n=44 if H else 12
    profile=form if H else form[[0,2,4,5,7,8,10,11,13,14,15,16,17,19,21,22,24,25]]
    m.grid([ring(row,n) for row in profile],'leather',True,cap=True)
    # 발목 입구에 가죽을 접어 만든 띠
    lip=[(1196,43,-46,45),(1197,47,-49,49),(1202,48,-50,50),
         (1210,47,-49,48),(1214,45,-47,47),(1215,43,-46,44)]
    m.grid([ring(r,32 if H else 12) for r in (lip if H else lip[1::2])],'black',True)
    # 앞코를 살짝 세우고 발뒤꿈치와 아치 사이에 빈 공간을 남긴다.
    def under(a,y,width,z0,z1):
        ca,sa=cos(a),sin(a)
        z=(z0+z1)*.5+(z1-z0)*.5*signpow(ca,.70)
        x=width*signpow(sa,.73)
        if z1>50:
            x*=1+.12*unit((z-39)/42)-.13*unit(1-abs(z-31)/42)
            x-=s*unit((z-66)/85)**2*4
            z-=s*unit((z-40)/78)*sa*4
            y-=8*unit((z-116)/37)**2+7*unit(1-abs(z-22)/46)**2
            y+=max(0,1429-y)*.42*unit((z-29)/58)
            y-=max(0,y-1420)*.87*unit((57-z)/55)
        return local([x,y,z])
    outsole=[(1414,38,-50,149),(1416,41,-53,152),(1419,42,-54,153),
             (1421,41,-53,152),(1424,42,-53,153),(1427,42,-53,153),
             (1434,41,-53,151),(1437,38,-51,146)]
    heel=[(1415,36,-52,12),(1423,38,-53,11),(1428,37,-52,10),
          (1435,36,-51,9),(1437,34,-49,8)]
    def cut(spec,mat,n,cap=False):
        m.grid([[under(T*(j/n-.5),*r) for j in range(n)] for r in spec],mat,True,cap=cap)
    cut(outsole if H else [outsole[i] for i in [1,3,6,7]],'ebony',40 if H else 12,True)
    cut([(y,w+.36,z0-.4,z1+.4) for y,w,z0,z1 in (outsole[:4] if H else outsole[2:4])],'sole',40 if H else 12)
    cut(heel if H else [heel[i] for i in [0,1,4]],'black',24 if H else 8,True)
    if H:
        cut([(y,w+.32,z0-.4,z1+.4) for y,w,z0,z1 in heel[1:3]],'sole',24)
        m.tube([under(a,1418,42,-54,153) for a in np.linspace(0,T,76)],.75,'stitch',5,True)
        for y in [1198,1210]:
            m.tube([p(a,y,3.2 if y>1200 else 4.4) for a in np.linspace(0,T,53)],1.4,'ebony',6,True)
        # 한쪽 가죽의 모서리를 다른 쪽 가죽 위에 얹고 따로 박음질한다.
        def trace(anchors,width,mat,n=5):
            ys=[y for a,y in anchors]
            angles=[a for a,y in anchors]
            points=[]
            for y in np.arange(ys[0],ys[-1]+1,4):
                points.append(p(np.interp(y,ys,angles),y,.70))
            m.tube(points,width,mat,n,True)
        for j in (-1,1):
            path=[(j*.71,1212),(j*.69,1240),(j*.68,1268),(j*.68,1295),
                  (j*.72,1311),(j*.72,1325),(j*.77,1344),(j*.84,1359),
                  (j*1.04,1377),(j*1.23,1390),(j*1.39,1416)]
            trace(path,1.05,'black',5)
            trace([(j*.18,1213),(j*.21,1280),(j*.24,1336),(j*.41,1360)],1.21,'black',5)
            trace([(j*2.55,1210),(j*2.52,1255),(j*2.61,1292),(j*2.64,1345),
                   (j*2.31,1382),(j*2.06,1416)],1.28,'ebony',5)
            for y in np.arange(1220,1308,8):
                m.tube([p(j*.26,y,1.25),p(j*.26,y+3,1.25)],.46,'stitch',4)
            for y in [1230,1257,1283,1309,1332]:
                m.ball(p(j*.154,y,.85),(1.37,1.42,1.2),'iron',6,3)
        # 앞코 덧가죽을 가르는 곡선
        arc=[]
        for t in np.linspace(-1,1,36):
            arc.append(p(t*1.03,1390+28*t*t,.86))
        m.tube(arc,1.23,'ebony',6)
        m.tube([q+[0,2,1.35] for q in arc],.48,'sole',4)
        for y in [1362,1372]:
            m.tube([p(a,y+12*sin(a)**2,.25) for a in np.linspace(-.76,.76,23)],.55,'ebony',5)
    # 두 줄 모두 발목의 곡면을 따라 오르되 교차점마다 위아래를 바꾼다.
    for j in (-1,1):
        line=[]
        for t in np.linspace(0,1,108 if H else 29):
            a=j*(t*4.87*pi)+s*.08
            y=1216+130*t+1.55*sin(5.3*t+s*.64)
            # 끈 한 가닥이 앞뒤를 지날 때마다 위아래로 엇갈린다.
            over=(.5+.5*j*cos(a))**3
            lift=((1.9 if H else 2.0)+over*(2.1 if H else 1.4))*unit((1-t)*15)
            line.append(p(a,y,lift))
        m.tube(line,2.15 if H else 2.55,'coal',7 if H else 3,True)
    if H:
        m.tube([p(a,1346,.9) for a in np.linspace(-2.73,2.73,50)],2.12,'black',6,True)
        m.tube([p(t,1216,1.03) for t in np.linspace(-pi,pi,45)],1.67,'black',5,True)
    else:
        for j in (-1,1):
            m.tube([p(j*a,y,1.26) for a,y in [(.22,1212),(.24,1252),(.24,1289),(.25,1309),(.27,1319),(.33,1330),(.39,1344)]],
                   1.35,'ebony',3)
        m.tube([p(t,1390+28*t*t,.55) for t in np.linspace(-1.03,1.03,9)],1.4,'black',3)
    knot=p(s*.105,1219,8)
    def near(x,y,z):
        return knot+V([x*cos(angle)+z*sin(angle),y,z*cos(angle)-x*sin(angle)])
    if H:
        m.ball(knot,(6.8,6.1,5.6),'coal',12,6)
        m.tube([near(-4,4,2),near(-3,1,6),near(0,-5,5),near(4,-6,2)],2.15,'ebony',7,True)
    for j in (-1,1):
        turn=4*j*s
        bow=[near(j*x,y+turn*t,z) for x,y,z,t in [
             (0,-1,0,0),(13,-8,1,.6),(23,-9,-2,1),(27,-1,-3,1),
             (23,5,0,.9),(13,5,2,.6),(0,1,2,0)]]
        m.tube(bow,2.4 if H else 3,'coal',7 if H else 3)
        length=35+7*s*j
        ends=[near(j*x,y,z) for x,y,z in [(0,3,2),(8,11,7),(12,22,6),(18,length,1)]]
        m.tube(ends,2.03 if H else 2.55,'coal',7 if H else 3)
        if H:
            m.tube([ends[-1]+[-j,-4,0],ends[-1],ends[-1]+[j,3.3,-1]],[2.17,2.49,1.65],'brass',7,True)
