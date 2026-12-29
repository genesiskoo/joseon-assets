from workshop import *


def doublet(m):
    H=m.hero
    m.group("Jeogori · lining",spine)
    m.lathe([(251,0,-6,28,30),(273,0,-2,39,41),(318,0,0,65,60),
             (356,0,2,76,66)],'silk',28 if H else 14,lambda p,a,i: (p[0],p[1]+(56-i*10)*max(0,cos(a))**4,p[2]))
    m.group("Jeogori · folds",spine)
    def folds(p,a,k):
        x,y,z=p
        f=max(0,cos(a))
        t=unit((370-y)/108)
        y+=t*(f**5*85+14*sin(a)**2)
        x-=5*t if H else 0
        z-=t*f**4*17
        pin=exp(-((y-481)/32)**2)
        # 허리에서 위로 퍼지는 주름은 어깨선보다 안으로 모인다.
        q=(y-348)/131
        theta=10*a-3.1*q+sin(2*a)
        d=(3.6*sin(theta)+2.4*sin(16*a+1.8*q)+1.3*cos(23*a+3*q))*(.72+.41*pin)
        def peal(c,dy,bias,h,w,strength):
            ang=math.remainder(a-c,T)
            zeta=(y-dy-bias*sin(ang)-9*sin(3*ang))/h
            return strength*exp(-(ang/w)**2)*(.75*exp(-((zeta-.96)/1.17)**2)-exp(-((zeta+.26)/.76)**2))
        d+=peal(.69,385,-106,12,.42,10)+peal(-.81,408,84,10,.49,9)
        d+=peal(.67,435,-62,13,.64,10)+peal(-.72,462,23,9,.58,12)
        d+=peal(.75,467,37,9,.59,11)+peal(2.4,445,-35,12,.56,11)
        d+=peal(-2.4,462,-23,9,.76,8)+peal(-2.15,404,72,8,.61,9)
        d+=max(0,cos(a*2.6+q*4))**4*pin*6
        depth=cos(a)*d
        if y>296 and f>.8:
            depth=min(depth,3.0+34*(1-f))
        return (x+d*sin(a),y+sin(3*a+q*6)*(3.6+4*pin),z+depth)
    from math import exp
    torso=[(255,0,0,33,32),(268,0,1,42,40),(281,0,1,63,48),(285,0,1,94,57),
             (296,0,0,130,69),(314,0,1,146,78),(344,0,0,137,84),(388,0,0,117,86),
             (417,0,2,105,81),(447,0,0,99,76),(464,0,0,103,79),(482,0,3,103,80),
             (492,0,2,91,72),(506,0,0,71,58)]
    if H:
        torso=[tuple((1-f)*V(a)+f*V(b)) for i,(a,b) in enumerate(zip(torso,torso[1:]))
               for f in np.arange(0,1,1/(2 if i<5 else 5))]+[torso[-1]]
    else:torso[7:8]=[(367,0,0,129,86),(399,0,0,114,84)]
    m.lathe(torso,'band',74 if H else 24,folds)
    # 여밈 앞 두 폭. 동정 위에 안쪽 깃과 어두운 바깥 깃이 각각 맞물린다.
    m.group('Goreum · collar',spine)
    m.strip([(-25,253,0),(-34,269,43),(-31,292,66),(-18,319,83),(-6,342,88),(9,363,90)],
            [8,10,10,10,9,9],'silk',3,[.38,.32,.21,0,0,0],5,('ink',.86) if H else None)
    m.strip([(25,253,0),(32,267,34),(27,292,59),(14,320,78),(-1,349,92),(-15,377,94),(-24,392,92)],
            [9,10,11,10,10,10,10],'silk',2.4,[-.33,-.32,-.19,0,0,0,0],5,('ebony',.78) if H else None)
    m.strip([(39,258,3),(49,283,41),(45,314,73),(30,345,86),
             (8,384,94),(-16,424,95),(-34,463,88),(-57,499,69)],
            [7,11,15,16,18,18,16,12],'lapel',2.4,[-.58,-.46,-.28,-.15,0,0,.1,.31],6,('piping',.82) if H else None)
    if H:
        m.strip([(-38,260,7),(-48,288,45),(-45,319,70),(-31,345,82),(-27,364,84)],
                [9,12,15,13,9],'indigo',3)
    # 검은 매듭 두 벌
    for j,(x,y,z) in enumerate([(-21,412,101),(-36,457,94)]):
        for s in (-1,1):
            m.strip([(x,y,z),(x+10*s,y,z+1),(x+23*s,y-1,z-1),(x+30*s,y-4,z-4)],[5,5,9,7],
                    'knot',3,[.25,-.4,.32,0],4,('ink',.67) if H else None)
        m.tube([(x-4,y+5,z+3),(x,y,z+6),(x+4,y-5,z+2)],[5.3,6,5.5],'coal',8 if H else 5)
        if H:m.ball((x-3,y+4,z+7),(2.2,1.6,1.9),'brass',6,3)


def panels(m):
    H=m.hero
    for s in (-1,1):
        side='L' if s>0 else 'R'
        def drape(p):
            x,y,z=p
            base=chain(y,[(490,'Hips'),(602,'Hips'),(885,'Hem.'+side),(1100,'Hem.'+side)])
            center=unit((abs(x)-29)/48)
            if z<0:base=mix(base,'Hips',.92*(1-center))
            return mix(base,'Thigh.'+side,(.28+.58*center)*unit((y-565)/154))
        m.group('Dopo · '+side, drape)
        def panel(index,start,end,left,right):
            rows=[]
            n=(37 if H else (12 if index==0 else 10))
            for k,t in enumerate([*np.linspace(0,.96,22),.983,1] if H else [0,.08,.21,.34,.59,.81,1]):
                row=[]
                for j in range(n+1):
                    u=j/n
                    a=start+(end-start)*u
                    if index==0:a+=(.312 if H else .243)*t**2.3*(1-u)+.003
                    if index==3:a+=.022*t*t*u
                    y=519+t*((1-u)*left+u*right-519+4.1*sin(u*pi*2+.4))
                    sharp=unit((1-t)/.4)
                    ridge=(4+8*t)*sin(13*a+2*t+.6*s)+3.1*cos(22*a-2.4*t)+1.9*sharp*sin(31*a)
                    rx=76+95*t**.57+89*t*t+ridge
                    rz=61+135*t**.62+19*t*t+ridge
                    if index==0:
                        rx-=29*t
                        rz+=16*t
                    if index==1:rx-=1*t
                    if index==2:rx-=5*t
                    if index==3:rz+=18*t
                    if index in (0,1):
                        w=sin(9.7*a+1.66*t*math.copysign(1,s)+s+.52*sin(4*t))
                        ridge2=(max(0,w)**3*9.5-7*max(0,-w)**4)*sin(2.62*t)
                        rz+=ridge2
                        y+=sin(8.2*a+1.7*s)*12*t*t
                    x=s*rx*sin(a)
                    z=rz*cos(a)+4-16*t*t
                    if not H:
                        front=sin(pi*t)**2*unit(1.42-a)*9
                        z+=front
                        x+=s*front*.54*sin(a)
                        flare=sin(pi*t)**1.3*unit((a-1.17)/.55)
                        x+=s*23*flare*sin(a)
                        z+=28*flare*cos(a)
                    if H:
                        f=sin(u*pi)
                        theta=a-(.25*t*t*(1-u) if index==0 else 0)
                        if index==0 and s>0:theta-=.38*t*t*(1-u)
                        if index==0 and s<0:theta+=.30*t*t*(1-u)
                        wave=(8*sin(12*theta+2*t+s*1.2)+4*sin(23*theta-4*t)+
                            7*sin(6*theta+t*5))*(.43+1.8*t)
                        # 안쪽 끝은 무릎을 스치고 바깥 폭만 바람에 들린다.
                        pleat=sin(12.3*theta+2.8*t+1.12*s+.48*sin(6*t+theta))
                        fine=cos(27.8*theta-3.1*t+.91*s)
                        wave+=((12+12*t)*max(0,pleat)**3-15*max(0,-pleat)**5+5*fine)*sin(pi*.86*t)
                        rx=76+197*t**.8+149*t*t+wave
                        rz=62+117*t**.73+68*t*t+wave
                        if index==0:
                            rz+=21*t
                            rx+=12*t*t
                        x=s*rx*sin(theta)+12*t*t
                        z=rz*cos(theta)+4-30*t*t
                        y=521+t*((1-u)*left+u*right-521)
                        y+=t**1.85*(30*sin(5*theta+1.2*s+t)+28*sin(3*theta+1.2*s)-55*sin(theta)**2+25*f)
                        if index==0 and s>0:
                            y+=t**2*39
                            z+=t*(23-53*u)
                        if s<0:
                            x-=45*t*t*sin(theta)**2
                            y-=24*t*sin(theta)**2
                        y+=t**2*(9*sin(12*theta+1.22*s+t)+19*sin(4.8*theta-2.3*t+1.3*s))
                        if index==0:
                            y+=t**2*(21*sin(pi*u*1.62+.9*s)-26*u)
                            x-=t*t*23*(1-u)
                        if index==1 and s>0:
                            y+=54*t**3*(1-u)
                            x+=37*t*t*sin(pi*u)
                        if index==1 and s<0:y-=68*t*t*(1-u)
                    row.append((x,y,z))
                rows.append(row)
            if H:
                for idx in [0,-1]:
                    m.tube([p[idx] for p in rows],1.33,'piping',5)
                hem=np.array(rows[-1])
                m.tube(hem,1.45,'piping',5)
                rows.append(hem*[.961,1,.965]+[0,-3,0])
            m.grid(rows,'panel' if index==0 else 'navy',flip=s<0,paint=lambda p,u,v:(u,.999*v))
        cuts=[(0,.91,1021,1010),(.79,1.67,1009,1006),(1.48,2.43,1085,1110),(2.28,pi,1093,1140)] if H else [
            (0,.93,1028,978),(.77,1.58,997,943),(1.46,2.43,1030,1065),(2.30,pi,1056,1098)]
        for i,params in enumerate(cuts):
            panel(i,*params)
        m.group('Dopo · Underside '+side,drape)
        m.grid([[(s*(sin(a)*(69+t*60)+t*7),522+301*t-12*t*sin(a),3+(54+t*65)*cos(a))
                for a in np.linspace(0,1.99,10 if H else 6)] for t in (0,.18,.43,.72,1)],'silk',flip=s<0)
        m.grid([[(s*(sin(a)*(70+t*129)),523+467*t+22*t*cos(a),-7+(64+t*112)*cos(a))
                for a in np.linspace(1.1,pi,13 if H else 6)] for t in (0,.18,.43,.72,1)],'indigo',flip=s<0)


def sash(m):
    H=m.hero
    m.group('Dae · Cinch',spine)
    def wrinkles(p,a,i):
        x,y,z=p
        return (x+1.2*sin(a*7),y+3*sin(2*a+.23*i)-1.5*cos(4*a+i),z+1.8*sin(8*a+i*.07))
    m.lathe([(485,0,0,79,66),(491,0,0,85,78),(503,0,0,84,79),(514,0,0,80,75),
             (532,0,0,83,76),(540,0,0,82,76),(546,0,0,78,72)],'red',40 if H else 21,wrinkles)
    for j in range(3):
        line=[]
        for a in np.linspace(-pi*.73,pi*.73,31 if H else 11):
            x=sin(a)*82
            z=(80 if cos(a)>0 else 79)*cos(a)+4
            y=500+13*j+(-1)**j*11*sin(a-.22)+2.3*cos(a*3+j)
            line.append((x,y,z))
        m.tube(line,(8.4,3.9),'red' if j!=1 else 'wine',8 if H else 4)
    for x,j in [(-35,1),(-27,-1),(-19,-1)]:
        m.tube([(x+4*j,514,84),(x,522,95),(x-3*j,533,96),(x-5*j,538,89)],
               [(5,7),(8,8),(7,7),(4,6)],'red' if x!=-27 else 'wine',10 if H else 5,caps=True)
    def wt(p):return chain(p[1],[(536,'Hips'),(638,'Ribbon1'),(770,'Ribbon2')])
    m.group('Dae · Wind',wt)
    if H:
        m.strip([(-30,527,89),(-52,562,103),(-91,594,137),(-146,634,190),(-214,655,252),
                (-278,643,196),(-365,610,197),(-423,636,166),(-467,687,127),(-484,757,114)],
            [10,16,20,19,18,21,26,31,31,8],'red',4,[0,.3,.45,.08,.2,1.1,2.13,2.9,2.97,1.09],7,('wine',1))
        m.strip([(-21,529,97),(-29,582,123),(-50,639,164),(-101,687,192),(-149,715,232),
                (-225,726,243),(-316,737,206),(-420,769,184),(-474,854,157)],
            [10,16,18,20,24,24,24,35,13],'red',4,[0,.1,.22,.61,.08,-.62,-1.43,-2.68,-2.46],7,('wine',.92))
    else:
        m.strip([(-21,528,94),(-31,584,135),(-42,631,175),(-50,696,202)],[10,17,19,24],'red',4,[0,.24,-.14,-.2],5)
        m.strip([(-30,527,91),(-51,559,128),(-89,616,168),(-151,667,189),(-207,715,156),
                (-234,774,98),(-217,824,58),(-245,876,33),(-236,911,17)],
            [10,14,14,18,18,22,25,17,6],'red',3,[0,.3,.47,.07,.12,.63,2.4,2.84,1.7],5)


def ornaments(m):
    H=m.hero
    def braid(p):
        return mix(spine(p),'Head',unit((380-p[1])/186))
    m.group('Gat · Beads',braid)
    for s in (-1,1):
        x=51*s
        line=[headpoint((x,165,11),H),headpoint((x,209,24),H), (x-5*H,255,59),(x-8*H,307,89),
          (x-11*H,353,110),(x-10*H,418,112),(x-7*H,473,108),(x-4*H,506,99)]
        if s>0:line.extend([(51,538,116),(51,561,138)])
        line=V(line)
        m.tube(line,1.15 if H else 1.45,'cord',7 if H else 4)
        def point(y):
            return V([np.interp(y,line[:,1],line[:,j]) for j in range(3)])
        if H:
            for j,y in enumerate(np.arange(line[0][1]+9,line[-1][1],7.1)):
                m.ball(point(y),(1.8,3.6,1.8),'cord' if j%4 else 'wine',7,4)
        for j,y in enumerate([223,257,303,311,359,422,475,497]):
            be=point(y)
            mat='jade' if j in (2,4) else 'brass'
            r=3.4 if mat=='jade' else 2.65
            m.ball(be,(r,4.9,r),mat,9 if H else 4,5 if H else 2)
            if H:
                m.ball(be+[0,4.5,0],(2,1.3,2),'gold',6,3)
                m.ball(be+[0,-4.5,0],(2,1.3,2),'gold',6,3)
        if s==-1 and H:
            m.tube([point(503),(-61,514,104),(-56,523,102),(-51,514,104),point(503)],1,'brass',6)
    m.group('Norigae · Blue glass','Hips')
    m.ball((51,570,142),(16.3,16.3,15.9),'brass',20 if H else 8,9 if H else 4)
    m.ball((51,569,145),(15.3,15.3,15.3),'jade',22 if H else 9,12 if H else 4)
    m.ball((46.1,562.2,158.3),(2.25,1.96,.55),'glint',9 if H else 4,4 if H else 2)
    m.ball((54,589,145),(5,6,5),'cord',8 if H else 5,4 if H else 2)
    m.lathe([(591,54,146,4,5),(604,55,156,7,6),(650,57,178,12,10),(666,57,185,14,10)],
            'red',18 if H else 8,lambda p,a,i:(p[0],p[1]+1.3*sin(a*4),p[2]+sin(a*8)),True)
    if H:
        for j in range(22):
            a=T*j/22
            m.tube([(54+4*sin(a),593,146+4*cos(a)),(55+7*sin(a),607,156+6*cos(a)),
                    (57+14*sin(a),657,183+10*cos(a)),(57+15*sin(a),668+3*sin(a*7),185+11*cos(a))],
                   1.1,'cord' if j%3==0 else 'crimson',4)
