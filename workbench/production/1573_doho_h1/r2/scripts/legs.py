"""바지 무릎의 사선과 발목에서 반대 방향으로 접히는 천."""
from workshop import *
from math import exp
from boots import boot

def trousers(m):
    H=m.hero
    for s in (-1,1):
        side='L' if s==1 else 'R'
        def skin(p):
            return chain(p[1],[(540,'Hips'),(661,'Thigh.'+side),(893,'Thigh.'+side),(974,'Calf.'+side),
                                  (1286,'Calf.'+side),(1350,'Foot.'+side)])
        m.group('Baji · '+side,skin)
        def center(y):
            if H:
                return (s*np.interp(y,[513,625,762,940,1174,1350],[29,49,95,148,172,202])+9*sin(y/120),
                   np.interp(y,[513,789,932,1162,1280],[1,-2,-26*s,-43*s,-43*s]))
            return s*np.interp(y,[513,762,940,1174,1344],[39,77,95,122,132]),8*sin(y/120)
        def fold(p,a,k):
            x,y,z=p
            if y<873:
                t=unit((y-910)/212)
                r=3.1*sin(a*7+k*.21)+1.65*cos(a*15-k*.52)
                return (x+sin(a)*r,y+10*sin(a*3+k*.81)+11*cos(a*2.1),z+cos(a)*r)
            A=a*s
            h=unit((y-870)/256)
            cuff=unit((1220-y)/26)
            # 무릎에서 발목까지 이어지는 한 방향 장력과 군데군데 반대로 꺾이는 골.
            fwd=max(0,cos(a))
            twist=1.07*sin(4*h-.32*s)+.45*s
            wave=sin(6*A+twist)+.51*cos(9*A-3*h+s)
            r=(4.1+1.47*h)*wave+1.68*cos(14*A+twist)+1.35*sin(17*A-twist)
            def pinch(y0,angle,dist,radius,waist,amplitude):
                da=math.remainder(A-angle,T)
                ay=y-y0-dist*(sin(da)+.23*sin(da*3))
                q=ay/waist
                return amplitude*exp(-(da/radius)**2)*(.63*exp(-((q-1.23)/.81)**2)-exp(-q*q))
            r+=pinch(1012-7*s,-.3,69,.93,16,13)
            r+=pinch(1047+13*s,.47,-52,.71,14,10)
            r+=pinch(1089-6*s,-.18,-46,1.10,14,13)
            r+=pinch(1137+4*s,.41,37,1.0,9,11)
            r+=pinch(1172-2*s,-.14,-28,1,8,9)
            r+=pinch(1078,-2.7,52,1.09,16,12)
            if H:
                r+=.97*sin(21*A+s+h*3)+1.05*sin(29*A+6*h)
            # 하단의 세 겹 접힘은 단면의 높이가 서로 만나는 곳에서 엇갈린다.
            w=unit((y-1070)/120)
            dy=12*sin(A*2+1.5*s+3*h)+7*cos(4*A+twist)+4*sin(6*A+twist)
            dy+=(9+5*s)*sin(A+.61*s)*cos((y-1112)*.055)*w
            slim=1-.36*unit((y-1091)/64)
            return (x+cuff*r*sin(a)*slim,y+cuff*dy*.93,z+cuff*r*cos(a))
        dims=[(552,32,34),(612,45,48),(733,61,64),(872,74,83),(973,70,80),
             (1048,73,84),(1091,78,89),(1111,82,86),(1123,77,84),(1132,63,69),
             (1143,75,80),(1159,71,74),(1168,54,59),(1184,61,68),(1196,54,58),(1208,41,42),(1220,34,36)]
        if H:
            dims[3:]=[(872,74,83),(918,72,81),(963,70,80),(980,71,81),(997,73,82),
                (1011,74,83),(1027,74,81),(1042,73,83),(1058,75,85),(1071,78,85),(1081,78,88),
                (1094,79,90),(1104,85,88),(1114,83,88),(1119,79,85),(1123,69,75),(1128,63,70),
                (1133,72,77),(1140,76,82),(1147,76,81),(1153,67,75),(1159,56,66),
                (1162,56,59),(1165,60,67),(1172,62,69),(1179,60,67),(1183,54,62),(1187,47,54),
                (1191,51,58),(1197,53,56),(1203,45,49),(1211,36,40),(1220,34,36)]
        m.lathe([(y,*center(y),w,d) for y,w,d in dims],'pant',54 if H else 20,fold,True)
        boot(m,s,side,skin,center)
