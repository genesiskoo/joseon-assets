"""도포의 어깨판, 넓은 소매, 속소매와 토시를 각 자세에서 입체 재단한다."""
from workshop import *
from hands import palm,hand_right,hand_left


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
        # 골의 양쪽 높이와 양 끝의 감쇠를 달리해 당긴 천과 눌린 천을 구분한다.
        def folds(j,a):
            d=0.
            for center,lean,curve,angle,span,width,height in [
                (4.9,2.1,-1,.55,2.1,.80,9), (6.7,-1.9,1,.48,2.2,.77,12),
                (7.8,2.3,.9,-.5,1.5,.88,11),(9.2+s*.38,-1.8,-1,.32,1.25,1.06,15),
                (11.8+s*.31,1.3,-1.1,-.2,1.3,.96,13),(13.65,-1.1,.7,.5,1.4,.76,10),
                (8.53,1.66,.85,-1.5,2.4,.72,8), (12.3,-2.6,.88,-1.31,1.8,.87,11),
                (14.4,1.8,-1.87,-1.6,2.1,.73,9),
                (7.3,-2.7,-.64,2.85,1.2,.81,11),(10.7,2.3,.92,3.2,1.3,.93,13),
                (13.1,-1.4,.9,3,1.1,.98,9)]:
                ang=a-angle
                b=1-cos(ang)
                z=(j-center-lean*sin(ang)-curve*b)/width
                if abs(z)<3:
                    d+=height*math.exp(-span*b)*(.77*math.exp(-((z+.88)/.73)**2)
                        -math.exp(-(z/.50)**2)+.32*math.exp(-((z-1)/.93)**2))
            return d
        def lining(hem,anchor):
            center=hem.mean(axis=0)
            rows=[hem]
            for scale,depth in ([(.98,.02),(.93,.13),(.80,.44),(.63,.77),(.44,.96)]
                                  if H else [(.89,.12),(.43,.98)]):
                rel=hem-center
                if H:
                    a=T*(np.arange(len(hem))/len(hem)+.385)
                    rel=rel*(1+np.sin(4*a+2.2*depth)[:,None]*.17*sin(pi*depth))
                rows.append(rel*scale+center*(1-depth)+anchor*depth)
            m.grid(rows,'indigo',True,flip=s>0,paint=lambda p,u,v:(.09+.82*u,.07+.86*v))
            end=anchor+.43*(rows[-1]-anchor)-([0,0,6] if H else [6*s,0,0])
            m.grid([rows[-1],end],'lapel',True,flip=s>0,cap=True)
        if not H:
            from pigment import SLEEVE,LINES
            profile=SLEEVE
            def section(k,n,extra=0):
                x,y,w,r=profile[k]
                row=[]
                for i in range(n):
                    a=(i/n-.5)*T
                    d=sin(a)
                    f=(.55*folds(k,a)+3*sin(5*a+k*.21)+2*cos(3*a-k*.36))*(1-.75*max(0,-d)**3)+extra
                    yy=y+(w+f)*d
                    # 겨드랑이에서 부채처럼 벌어지는 골을 따라 팔꿈치의 천이 당겨진다.
                    da=max(0,cos(a))
                    anchor=unit((x-101)/76)*unit((352-x)/60)
                    corr=0.
                    for slope,intercept,rise,thickness,cx,damping in LINES:
                        crease=(yy-intercept-slope*(x-185)-6*sin(x*.044))/thickness
                        corr+=rise*math.exp(-((x-cx)/damping)**2)*(.78*math.exp(-((crease+.94)/1.0)**2)-math.exp(-crease**2))
                    f2=(1.1*sin(5*a+k*.52)+1.28*cos(8*a-k*.47))
                    row.append((s*(x-11*d+f*.29),yy+anchor*f2*1.75,
                                cos(a)*(r+.79*f)*(1-.21*d)+da**.7*anchor*corr))
                return V(row)
            sleeve=[section(k,21) for k in range(len(profile))]
            m.grid(sleeve,'elbow',True,flip=s>0)
            lining(sleeve[-1],V([287*s,384,0]))
            m.grid([section(k,13,e) for k,e in enumerate((-3,2,7,10,8))]+
                   [section(4,13,-1)],'navy',True,flip=s>0,paint=lambda p,u,v:(.06+.88*u,.06+.88*v))
            m.tube([(305*s,369,0),(330*s,362,0),(342*s,360,0),(352*s,359,0)],
                   [24,31,34,26],'silk',10,True)
            cuff=[(341*s,356,0),(361*s,357,0),(387*s,357,0),(416*s,358,0),(442*s,359,0)]
            palm(m,s,weight)
        else:
            # 어깨와 팔꿈치, 소매 끝을 한 장으로 잇는다. 단면의 기울기를
            # 서서히 돌려 팔을 굽힐 때도 뒤쪽을 향해 열리는 틈이 생기지 않게 한다.
            profile=[
                (58,344,0,42,41,.08,0),(91,348,0,53,58,.18,0),
                (118,351,0,62,69,.30,.01),(137,357,1,65,72,.42,.03),
                (155,368,3,62,65,.53,.04),(181,386,4,62,63,.62,.08),
                (195,399,4,61,60,.68,.14),(207,412,6,59,58,.76,.21),
                (221,431,9,65,61,.84,.34),(234,450,14,69,64,.89,.57),
                (243,469,26,72,65,.93,.83)]
            if s<0:
                profile += [(245,480,46,85,78,.91,1.10),(245,490,68,87,78,.91,1.32),
                    (242,497,89,88,78,.9,1.48),(240,500,110,87,75,.86,1.57),
                    (237,500,126,81,70,.82,1.62),(236,500,132,79,69,.82,1.65)]
            else:
                profile += [(248,487,42,87,82,.95,1.06),(247,504,58,89,84,.93,1.30),
                    (239,518,75,90,82,.90,1.48),(229,532,91,88,81,.85,1.64),
                    (217,540,101,82,71,.78,1.78),(211,544,105,80,68,.74,1.85)]
            def section(spec,j,extra=0):
                x,y,z,w,r,tilt,turn=spec
                u=V([-sin(tilt),cos(tilt),0])
                v=V([-cos(tilt)*sin(turn),-sin(tilt)*sin(turn),cos(turn)])
                row=[]
                for i in range(80):
                    a=T*(i/80+.385)
                    t=j/16
                    pleat=(1+4*t)*sin(5*a+3*t)+1.6*sin(8*a-2*t)+3.1*cos(3*a-4*t+s*.3)
                    pleat+=1.14*folds(j,a)*unit((j-2)/2)
                    # 하단의 처진 천에 세로 장력을 준다.
                    hang=unit((j-10)/6)
                    pleat+=hang*(5.4*cos(4*a+.7*s)+4*sin(7*a+2*t))
                    w0=w+pleat+extra
                    r0=r+pleat+extra
                    p=V([x,y,z])+u*w0*sin(a)+v*r0*cos(a)
                    p[1]+=hang*(23*(.5+.5*sin(a-.75))**4+4*sin(3*a))
                    # 소맷부리가 위팔을 파고들지 않도록 위와 아래 끝에 다른 깊이를 준다.
                    b=unit((j-11)/5)
                    if s<0:
                        p[2]+=b*((p[1]-500)*.10+2.6*sin(4*a))
                    else:
                        p[2]+=b*((p[0]-211)*.36-(p[1]-544)*.31)
                    p[0]*=s
                    row.append(p)
                return V(row)
            def smooth(ctrl):
                c=V([ctrl[0]]+ctrl+[ctrl[-1]])
                for j,(a,b,d,e) in enumerate(zip(c,c[1:],c[2:],c[3:])):
                    for k in range(6):
                        u=k/6
                        yield .5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+
                                  (3*(b-d)+e-a)*u**3),j+u
                yield ctrl[-1],len(ctrl)-1
            sleeve=[section(spec,j) for spec,j in smooth(profile)]
            # 팔이 깊게 접힌 안쪽만 재단선을 따라 펴서 겹치는 단면을 정리한다.
            sleeve=V(sleeve)
            a=T*(np.arange(80)/80+.385)
            start,stop,angle,span=(6,14,.05,4) if s<0 else (10,16,.77,.84)
            safe=np.exp(-span*(1-np.cos(a-angle)))[:,None]
            for k in range(6*start,6*stop):
                f=(k-6*start)/(6*(stop-start))
                chord=sleeve[6*start]*(1-f)+sleeve[6*stop]*f
                sleeve[k]+=(chord-sleeve[k])*safe*.88
            m.grid(sleeve,'navy',True,flip=s>0,paint=lambda p,u,v:(.045+.91*u,.04+.935*v))
            shoulder=[section(spec,j,np.interp(j,[0,1,2,3,4],[-3,2,5,7,10]))
                      for spec,j in smooth(profile[:5])]
            for x,y,e in [(159,371,10),(162,373,9),(163,374,7),(162,373,-2)]:
                shoulder.append(section((x,y,3,62,65,.53,.04),4,e))
            m.grid(shoulder,'navy',True,flip=s>0,paint=lambda p,u,v:(.06+.88*u,.06+.88*v))
            seam=shoulder[-2]
            m.tube([*seam,seam[0]],1.1,'piping',5,caps=True)
            hem=sleeve[-1]
            anchor=V((-236,473,96) if s<0 else (235,525,68))
            lining(hem,anchor)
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
            axis=norm(q-p)
            sidev=norm(np.cross(axis,[0,0,1]))
            up=norm(np.cross(sidev,axis))
            m.tube([anchor-[0,0,15],anchor,.5*anchor+.5*p,p,p+.32*(q-p)],
                [(20,20),(25,25),(25,24),(24,24),(23,22)],'lapel',20,True)
            # 손목 안쪽은 조이고 검을 든 쪽만 아래로 한 겹 처지게 감싼다.
            def linen(k,r,slant):
                line=[]
                for j in range(40):
                    a=T*(j/40-.5)
                    tilt=slant*(sin(a+.28)+.49*cos(a)+.23*cos(2*a))+1.8*sin(3*a+k*.08)
                    pleat=1.35*sin(5*a-.06*k)+1.58*cos(3*a+.08*k)
                    line.append(p+axis*(k+tilt)+(r+pleat)*(sidev*sin(a)+up*cos(a)))
                return V(line)
            if s<0:
                m.tube([p+axis*k for k in (-31,-26,-13,0,5)],[22,26,28,28,28],'leather',24,True)
                rings=[(-40,21,-4),(-35,29,-6),(-32,33,-8),(-28,36,-9),(-23,35,-9),
                       (-21,32,-9),(-17,36,-10),(-9,34,-12),(-5,35,-12),(-3,31,-12),(-4,26,-11)]
                flap=[(-22,31,-12),(-20,37,-13),(-17,38,-15),(-8,38,-18),
                      (-5,37,-19),(-3,34,-19),(-4,26,-19)]
                m.grid([linen(*ring) for ring in flap],'silk',True,paint=lambda p,u,v:(.09+.82*u,.12+.76*v))
            else:
                rings=[(-9,26,4),(-5,31,4),(1,31,3),(4,26,3)]
            m.grid([linen(*ring) for ring in rings],'silk',True,cap=True,paint=lambda p,u,v:(.09+.82*u,.08+.84*v))
        m.group('Bracer · '+side,weight)
        if H:
            skin=[]
            for i,t in enumerate(np.linspace(0,1,25)):
                path=V(cuff)
                k=min(3,int(4*t))
                p=path[k]+(t*4-k)*(path[k+1]-path[k])
                delta=np.gradient(path,axis=0)
                axis=norm(delta[k]+(4*t-k)*(delta[k+1]-delta[k]))
                tangent=norm(np.cross(axis,[0,0,1]))
                outward=norm(np.cross(tangent,axis))
                ring=[]
                for j in range(24):
                    a=T*j/24
                    r=28.45-10.8*t+.47*sin(4*a+3*t)+.31*cos(2*a-4*t)
                    r+=.72*sin(32*t+2*sin(a-1))*sin(pi*t)
                    ring.append(p+(outward*cos(a)+tangent*sin(a))*r)
                skin.append(ring)
            m.grid(skin,'leather',True,cap=True)
        else:
            m.tube(cuff,[28,26,22.8,19.3,18],'leather',10,True)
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
                a=q*(t-.54)*7.75+.18
                l.append(coord(t)+(30-t*10.42)*(sidev*sin(a)+up*cos(a)))
            m.tube(l,1.3,'cord',6 if H else 4)
        if H:
            v=coord(.54)+up*24.8+sidev*4
            m.ball(v,(2.4,2.4,2.4),'brass',7,3)
            if s>0:
                m.tube([(190,576,130),(195,610,126),(195,628,127)],1.1,'cord',5)
                m.ball((195,628,127),(4,5,4),'brass',8,3)
                m.tube([(195,633,127),(197,648,129),(195,682,130)],[3,5,8],'red',9,True)
