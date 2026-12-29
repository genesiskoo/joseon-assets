"""도포의 어깨판, 넓은 소매, 손등 보호대와 손가락을 각 자세에서 입체 재단한다."""
from workshop import *


def sleeves(m):
    H=m.hero
    for s in (-1,1):
        side='L' if s==1 else 'R'
        def weight(p):
            return chain(abs(p[0]),[(81,'Chest'),(143,'Upper.'+side),(206,'Upper.'+side),
                     (272,'Fore.'+side),(409,'Fore.'+side),(449,'Hand.'+side)])
        def fabric(p):
            return mix(weight(p),'Sleeve.'+side,unit((p[1]-387)/169)*unit((abs(p[0])-174)/128))
        m.group('Sleeve · '+side,fabric)
        def form(profile,mat,angle=0,tuck=0,n=12):
            rows=[]
            for j,(x,y,z,ry,rz) in enumerate(profile):
                line=[]
                t=j/(len(profile)-1)
                for i in range(n):
                    a=(i/n-.5)*T
                    d=sin(a)
                    drop=(d+1)*.5
                    style=sin(6*a+5*t)+.61*sin(9*a-2*t)+.48*cos(3*a-7*t)
                    pleat=2.5*style+tuck*(sin(9*a+6*t)+cos(5*a-5*t))
                    r=ry+pleat
                    slant=angle*(1-.4*t)
                    q=cos(slant)*d*r
                    dx=sin(slant)*d*r
                    position=x-dx+tuck*1.3*cos(4*a+9*t)-t**2*11*drop
                    line.append((s*position,y+q+style*tuck,z+cos(a)*(rz+.9*pleat)*(1.1-.27*drop)))
                rows.append(line)
            m.grid(rows,mat,True,flip=s>0)
            return rows
        if not H:
            profile=[(80,349,0,46,52),(125,351,0,66,72),(148,356,0,69,72),(169,361,0,68,68),
                     (194,371,0,58,59),(208,383,0,71,57),(223,391,0,77,58),(232,391,0,72,51),
                     (246,404,0,89,55),(258,411,0,92,52),(278,421,0,109,54),(291,428,0,112,53),
                     (321,440,0,133,48),(343,440,0,131,49)]
            form(profile,'navy',.105,4.2,21)
            form([profile[-1],(339,441,0,118,42),(307,435,0,100,36),(272,423,0,71,28)],'lining',.06,1,21)
            form([(94,345,0,48,50),(119,349,0,64,70),(144,358,0,76,76),(171,363,0,72,76),(191,369,0,68,70),(194,369,0,61,63)],'navy',.22,2.6,14)
            form([(317,360,0,22,23),(339,360,0,30,29),(346,360,0,32,31),(353,360,0,26,26)],'silk',0,.3,10)
            cuff=[(341*s,356,0),(361*s,357,0),(387*s,357,0),(416*s,358,0),(442*s,359,0)]
            palm(m,s,weight)
        else:
            # 어깨와 팔꿈치, 소매 끝을 한 장으로 잇는다. 단면의 기울기를
            # 서서히 돌려 팔을 굽힐 때도 뒤쪽을 향해 열리는 틈이 생기지 않게 한다.
            profile=[
                (58,344,0,42,41,.08,0),(91,348,0,53,58,.18,0),
                (118,351,0,62,69,.30,.01),(137,357,1,65,72,.42,.03),
                (155,368,3,68,72,.53,.04),(181,386,4,72,74,.62,.08),
                (195,399,4,73,73,.68,.14),(207,412,6,68,67,.76,.21),
                (221,431,9,73,73,.84,.34),(234,450,14,80,76,.89,.57),
                (243,469,26,80,76,.93,.83)]
            if s<0:
                profile += [(245,480,46,85,78,.91,1.10),(245,490,68,87,78,.91,1.32),
                    (242,497,89,88,78,.9,1.48),(240,500,110,87,75,.86,1.57),
                    (237,500,126,85,73,.82,1.62),(236,500,132,83,71,.82,1.65)]
            else:
                profile += [(248,487,42,87,82,.95,1.06),(247,504,58,89,84,.93,1.30),
                    (239,518,75,90,82,.90,1.48),(229,532,91,88,81,.85,1.64),
                    (217,540,101,85,74,.78,1.78),(211,544,105,84,73,.74,1.85)]
            def section(spec,j,extra=0):
                x,y,z,w,r,tilt,turn=spec
                u=V([-sin(tilt),cos(tilt),0])
                v=V([-cos(tilt)*sin(turn),-sin(tilt)*sin(turn),cos(turn)])
                row=[]
                for i in range(40):
                    a=T*(i/40+.385)
                    t=j/16
                    pleat=(1.1+2.9*t)*sin(5*a+4*t)+1.6*sin(8*a-2*t)+2.2*cos(3*a-5*t)
                    # 굽힌 팔꿈치에서 접히는 옷의 골은 길이 방향을 비스듬히 가로지른다.
                    crease=(.5+.5*cos(3*a+2*t+s*.33))**3
                    bend=max(0,1-abs(j-8)/5)
                    phase=1.71*j+2.3*sin(a+.08*j)+.34*s
                    pleat+=bend*(5.7*sin(phase)-5.9*crease+1.9*cos(2*phase))
                    pleat+=max(0,1-abs(j-12)/5)*3.2*sin(7*a+2.6*t)
                    p=V([x,y,z])+u*((w+pleat+extra)*sin(a))+v*((r+pleat+extra)*cos(a))
                    # 소맷부리가 위팔을 파고들지 않도록 위와 아래 끝에 다른 깊이를 준다.
                    b=unit((j-11)/5)
                    if s<0:
                        p[2]+=b*((p[1]-500)*.10+2.6*sin(4*a))
                    else:
                        p[2]+=b*((p[0]-211)*.36-(p[1]-544)*.31)
                    p[0]*=s
                    row.append(p)
                return V(row)
            def soften(lines):
                # 가운데 단면을 하나씩 추가해 원래 크기와 입구 단면을 보존한다.
                smooth=[]
                for k,(a,b) in enumerate(zip(lines,lines[1:])):
                    before=lines[max(0,k-1)]
                    after=lines[min(len(lines)-1,k+2)]
                    smooth.extend([a,(9*(a+b)-before-after)/16])
                return smooth+[lines[-1]]
            sleeve=[section(spec,j) for j,spec in enumerate(profile)]
            m.grid(soften(sleeve),'navy',True,flip=s>0,
                   paint=lambda p,u,v:(.045+.91*u,.04+.935*v))
            # 겹어깨의 안쪽은 몸통 속에서 시작하고 둥근 끝은 바탕 소매로 감아 붙인다.
            shoulder=[section(spec,j,k) for j,(spec,k) in enumerate(zip(profile[:5],(-3,2,6,8,8)))]
            shoulder.append(section((161,372,3,68,72,.53,.04),4,7))
            shoulder.append(section((163,374,3,68,72,.53,.04),4,5))
            shoulder.append(section((164,375,3,68,72,.53,.04),4,-1))
            m.grid(soften(shoulder),'navy',True,flip=s>0,
                   paint=lambda p,u,v:(.05+.90*u,.05+.91*v))
            seam=shoulder[-2]
            m.tube([*seam,seam[0]],1.22,'piping',5,caps=True)
            # 안감은 입구와 같은 정점에서 출발해 손목 깊숙이 모인다.
            hem=sleeve[-1]
            anchor=V((-236,473,96) if s<0 else (235,525,68))
            center=hem.mean(axis=0)
            inner=[]
            for scale,depth in [(1,0),(.977,.02),(.93,.12),(.80,.44),(.66,.78),(.46,1)]:
                inner.append((hem-center)*scale+center*(1-depth)+anchor*depth)
            m.grid(inner[:3],'indigo',True,flip=s>0)
            m.grid(inner[2:],'indigo',True,flip=s>0,paint=lambda p,u,v:(u,.6+.4*v))
            m.grid([inner[-1],anchor+.4*(inner[-1]-anchor)-[0,0,5]],'lapel',True,flip=s>0,cap=True)
            m.tube([*hem,hem[0]],1.55,'piping',6,caps=True)
            if s<0:
                cuff=[(-237,460,130),(-243,425,134),(-249,392,132),(-252,365,128),(-250,340,120)]
                hand_right(m)
            else:
                cuff=[(229,532,89),(208,544,106),(189,563,111),(166,583,110),(142,598,103)]
                hand_left(m)
            p,q=V(cuff[:2])
            # 옷 안쪽에서 팔을 감은 속옷이 토시 아래로 이어지고 흰 동정만 살짝 보인다.
            m.group('Sleeve · '+side,fabric)
            m.tube([anchor-[0,0,15],anchor,.51*anchor+.49*p,p,p+.32*(q-p)],
                   [(23,23),(31,34),(31,32),(29,29),(26,27)],'lapel',24,True)
            axis=norm(q-p)
            base=p+(1 if s<0 else -3)*axis
            if s<0:
                m.tube([base+k*axis for k in (-16,-12,-7,-2,2,5)],[29,37,36,33,35,32],'silk',24,True)
            m.tube([base+k*axis for k in (-1,0,4,7,8)],
                   [28,30,30.3,29.5,26],'silk',24,True)
        m.group('Bracer · '+side,weight)
        m.tube(cuff,[28,26,22.8,19.3,18],'leather',22 if H else 10,True)
        def coord(t):
            x=np.arange(5)*.25
            return V([np.interp(t,x,V(cuff)[:,j])for j in range(3)])
        for t,w in [(.06,30),(.19,28),(.81,21),(.93,20)]:
            m.tube([coord(t-.033),coord(t),coord(t+.033)],[w,w+1,w-.1],'coal',22 if H else 9)
        axis=norm(V(cuff[-1])-V(cuff[0]))
        sidev=norm(np.cross(axis,[0,0,1]))
        up=norm(np.cross(sidev,axis))
        for q in [-1,1]:
            l=[]
            for t in np.linspace(.15,.91,24 if H else 10):
                a=q*(t-.15)*8.4+.27
                l.append(coord(t)+(29-t*9.45)*(sidev*sin(a)+up*cos(a)))
            m.tube(l,1.5,'cord',6 if H else 4)
        if H:
            v=coord(.55)+up*23.6
            m.ball(v,(2.4,2.4,2.4),'brass',7,3)
            if s>0:
                m.tube([(190,576,130),(195,610,126),(195,628,127)],1.1,'cord',5)
                m.ball((195,628,127),(4,5,4),'brass',8,3)
                m.tube([(195,633,127),(197,648,129),(195,682,130)],[3,5,8],'red',9,True)


def palm(m,s,weight):
    side='L' if s>0 else 'R'
    m.group('Hand · '+side,weight)
    m.tube([(430*s,358,0),(451*s,359,0),(470*s,362,1),(482*s,366,1)],
           [(15,16),(17,18),(20,24),(17,21)],'skin',10,True)
    for i in range(4):
        z=17-i*11
        m.tube([(472*s,353,z),(486*s,358,z),(489*s,370,z),(480*s,377,z),(472*s,372,z)],
               [6,6.4,6.5,5.6,4.5],'skin',6,True)
    m.tube([(451*s,362,15),(461*s,369,22),(470*s,378,19),(478*s,380,14)],
           [8,8,7,5],'skin',6,True)


def finger(m,knuckles,sizes):
    start,mid,end=[V(p) for p in knuckles[-3:]]
    m.tube(knuckles,sizes,'skin',12,True)
    m.ball(knuckles[-1],(sizes[-1],sizes[-1],sizes[-1]),'skin',9,4)
    m.ball(mid,(sizes[-2],sizes[-2],sizes[-2]),'skin',9,4)
    m.ball(.36*mid+.64*end+[0,0,sizes[-1]*.94],(3.2,4.3,1.25),'silk',9,4)


def hand_right(m):
    m.group('Hand · Sword')
    m.tube([(-250,346,118),(-246,332,107),(-238,317,98),(-232,301,96),(-230,296,95)],
           [(15,15),(19,17),(25,15),(27,15),(21,11)],'skin',20,True)
    for j in range(4):
        x=-212-j*12
        y=309-(x+233)*.20
        z=108-(x+233)*.74
        r=6.1-(.45 if j==3 else 0)
        finger(m,[(x-5,y-10,96),(x-6,y-19,z-7),(x-1,y-17,z+7),(x+5,y-7,z+13),(x+6,y+2,z+11)],
               [7.9,7.1,7,r,4.9])
    finger(m,[(-227,324,97),(-221,317,108),(-232,316,118),(-244,311,128)],[11,9,7.7,6.3])


def hand_left(m):
    m.group('Hand · Hip')
    m.tube([(151,595,103),(134,600,102),(119,606,99),(108,613,98)],[(15,14),(20,16),(24,16),(20,15)],'skin',18,True)
    for j in range(4):
        x=102+j*4
        y=597+j*12
        z=105-j*3
        finger(m,[(x+23,y-2,104),(x+8,y-5,z+7),(x-5,y-3,z+12),(x-15,y+5,z+7),(x-15,y+12,z)],
               [7.6,7,6.4,5.8,4.6])
    finger(m,[(125,591,95),(114,581,95),(99,583,100),(88,590,101)],[10,8,7,6])
