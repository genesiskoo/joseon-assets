"""도호의 손. 자루 축을 따라 마디를 놓고 손톱과 피부 접힘도 같은 단면에서 만든다."""
from workshop import V, norm, sin, cos, T, np
from sword import _Axis


def _loft(m, origin, controls, across, n=18, nails=False, folds=(), mat='knuckle', square=.72, tendons=(), thumb=0):
    # 마디의 폭과 높이를 따로 다룬다. 굽힌 손가락의 등과 바닥은 조금 평평하다.
    rings=V([[*origin(*c[:3]),*c[3:]] for c in controls])
    if m.hero:
        a=np.vstack((rings[0],rings,rings[-1]))
        middle=(9*(a[1:-2]+a[2:-1])-a[:-3]-a[3:])/16
        rings=np.vstack((np.stack((rings[:-1],middle),1).reshape(-1,5),rings[-1]))
    def power(t):return np.copysign(abs(t)**square,t)
    surface=[]
    for line,t in zip(rings,np.gradient(rings[:,:3],axis=0)):
        tangent=norm(t)
        up=norm(np.cross(across,tangent))
        width=norm(np.cross(tangent,up))
        surface.append((line[:3],width*line[3],up*line[4]))
    def point(i,t,raise_by=0):
        p,w,h=surface[i]
        dx=power(sin(t))
        if tendons:
            # 손등 위에서 손가락 뿌리로 이어지는 힘줄. 손바닥 면은 변위하지 않는다.
            q=i/(len(surface)-1)
            strength=sin(q*T*.5)**1.3 * (1.5 if cos(t)>0 else .12)
            ridge=sum(np.exp(-((dx-d)/.134)**2) for d in tendons)
            raise_by+=strength*(ridge-.45)
        return p+w*dx+(h+raise_by*norm(h))*power(cos(t))
    m.grid([[point(i,T*(j/n-.5)) for j in range(n)] for i in range(len(surface))],
           mat,True,cap=True)
    if not m.hero:
        if thumb:
            # 낮은 해상도에서도 한눈에 보이는 엄지손톱. 양손의 단면 방향은 반대다.
            plate=[]
            angle=0 if thumb<0 else .5*T
            for i,k in enumerate((.72,.86,1,1.32,1.61)):
                j=3+int(k)
                t=k-int(k)
                def v(a):
                    return (1-t)*point(j,a,.475)+t*point(j+1,a,.475)
                mid=v(angle)
                width=(.27,.42,.53,.46,.32)[i]
                plate.append([mid+(v(angle+a*T/n)-mid)*width for a in (-1,0,1)])
            m.grid(plate,'nail')
        return
    # 얕은 피부 주름은 손가락 등쪽 일부에만 둔다.
    for i in folds:
        # 매끈한 직선이 되지 않게 짧고 긴 주름을 엇갈려 넣는다.
        phi=float(rings[2*i,0])*.26
        phase=sin(phi)
        for k in (0,1):
            span=.335+.08*phase-.102*k
            path=[]
            for a in np.linspace(-1,1,7):
                t=a*span+.18*phase*(1-2*k)
                v=.075+.22*(1-a*a)+.061*a
                path.append((1-v)*point(2*i,t,.054)+v*point(2*i+(1 if k else -1),t,.054))
            m.tube(path,[.010,.031,.066,.079,.069,.046,.011],'crease',4)
    if not nails:return
    nail=[]
    for k,span in enumerate([.25,.42,.50,.51,.44,.31]):
        r=-8+k
        nail.append([point(r,t,.105+.105*cos(2*t)) for t in np.linspace(-span,span,8)])
    m.grid(nail,'nail')
    m.tube(nail[0],[.014,.046,.073,.09,.09,.066,.04,.014],'crease',4)


def hand_right(m):
    """자루에 약지와 새끼를 말고, 엄지를 검지 옆으로 돌린다."""
    m.group('Hand · Sword')
    g=_Axis((-233,309,108),(1,-.20,-.74))
    _loft(m,g,[(-27,38,-4,11,11),(-26,30,-3,14.4,13.3),(-23,25,-3,16,13.9),
               (-17,19,-6,21,14.8),(-10,14,-9,26,13),(-5,6,-15,30,9.6),
               (-3,-5,-16,31,9),(-2,-11,-13,28.4,7.3),(-1,-15,-10,22.5,4.3)],
          g.d,48,tendons=(-.69,-.24,.22,.67))
    for j,(a,r,shift,lift) in enumerate([(21,6.5,-1,-.34),(7,6.8,3,-2.7),
                                         (-7,6.55,2.8,-.8),(-20,5.6,-2.2,3.7)]):
        # 검지에서 소지까지 손등이 비스듬히 낮아지고, 끝마디가 안으로 닫힌다.
        _loft(m,g,[
            (a*.8,-2,-15,r*.65,3.3),(a-1.4,-8+lift*.3,-14,r*1.03,6.1),(a-1,-14+lift,-12,r*1.12,6.95),
            (a,-17+lift,-7,r*1.04,6.6),(a+.85,-17.9+lift,-2,r*.90,5.6),
            (a+1.5,-17.3+lift,4,r*.97,6.0),(a+2.3,-15+lift,8,r*1.085,6.8),
            (a+2.8,-10+lift*.5,12.5,r*.95,5.57),(a+2.2,-5+lift*.4,15,r*.91,5.4),
            (a+1,0,15.7,r*.99,5.85),(a+.7,2.8,15.1,r*.81,5.3),
            (a,5.2+shift*.3,14,r*.80,4.9),(a-.4,8+shift*.6,12.6,r*.76,4.4),
            (a-.6,10+shift,11.2,r*.64,3.4),(a-.8,11+shift,10.1,r*.34,1.55)
        ],g.d,16,True,(6,9))
    _loft(m,g,[(-23,17.7,-5,6,7),(-13,19,.2,10.6,11.2),(1,20.7,2,10.3,10.7),
               (11,19,3,9,9),(21,17,4,8.5,8),(29,15,7,8,7.4),
               (31,12,10,7.55,6.9),(30,10,14,7.3,6.25),(27,9,17,6.3,5.8),
               (24,8,19,5.7,4.6),(21,7,19,4.3,3.9),(19,7,18,2,1.9)],
          g.u,18,True,(7,))


def hand_left(m):
    """칼집 위로 검지가 올라간다. 손등에서 각 손가락까지 힘줄이 이어진다."""
    m.group('Hand · Hip')
    g=_Axis((111,618,103),(.54,1,.31))
    _loft(m,g,[(-3,-45,-1,12,12),(-3,-37,1,14.9,14.5),(-3,-31,3,19,14),
               (-3,-25,7,22,13.5),(-3,-19,10,24,12),(-2,-13,13,25.5,10.7),
               (-2,-8,15,25,8),(-3,-4,16,22,6)],g.d,48,tendons=(-.76,-.24,.23,.69))
    _loft(m,g,[(-13,-31,-2,9.9,10),(-18,-22,-5,10,10),(-20,-12,-10,8.6,7.7),
               (-20,1,-14,7.8,7.3),(-19,10,-14,7.2,6.5),(-19,17,-10,6.7,6),
               (-18,20,-5,5.8,5),(-18,20,-2,2,1.7)],-g.d,16,True)
    for j,(a,r,b) in enumerate([(-22.5,6.18,1.3),(-9,6.7,1.4),(3.5,6.25,.1),(15,5.45,-2.3)]):
        # 검지가 닿는 칼집 입구는 몸통보다 넓고 나머지는 계단식으로 내려간다.
        out=(-4.7,-.6,-.2,.15)[j]
        _loft(m,g,[
            (a*.52,-29,8,r*.63,2.1),(a*.79,-20,13.3,r*.89,6),(a*.91,-12,16.6,r*1.22,7.45),
            (a,-6,18.1,r*1.1,7.1),(a+.55*out,1,17.25,r*.94,5.54),
            (a+.88*out,9,15.7,r*.93,5.43),(a+out,13.7+b,14.8,r*1.065,6.1),
            (a+out+.3,18.5+b,11.8,r*.95,5.8),(a+out+.6,20.5+b,7.1,r*.89,5.2),
            (a+out+.7,21.4+b,2.6,r*.91,5.1),(a+out+.6,21+b,-.3,r*.86,5.1),
            (a+out+.1,20+b,-4.2,r*.78,4.8),(a+out-.05,18.1+b,-7,r*.72,4.1),
            (a+out+.15,16+b,-8.6,r*.61,3.3),(a+out+.3,15+b,-9.4,r*.29,1.4)
        ],g.d,16,True,(3,6,9))


def palm(m,s,weight):
    """게임용. 검을 넣을 여유를 남겨 네 손가락과 엄지를 따로 구부린다."""
    side='L' if s>0 else 'R'
    m.group('Hand · '+side,weight)
    def axis(a,b,c):
        x=463+b
        # 팔목에서 손바닥을 아래로 돌려 검지가 앞쪽으로 오게 한다.
        return V([x*s,357+c*.864-a*.503+b*.103,1+a*.864+c*.503])
    across=V([0,-.503,.864])
    _loft(m,axis,[(0,-30,0,13,13),(0,-20,0,18,15),(1,-12,-1,21,13),
                 (0,3,-4,25,12),(0,12,-5,23,8),
                 (0,15,-5,19,5)],across,8)
    for i,(a,l,r) in enumerate([(18,0,6.2),(6,2.7,6.4),(-6,1.3,6.1),(-17,-2,5.25)]):
        _loft(m,axis,[(a*.86,6,-6,r*1.18,8),(a,16+l,-6,r*1.1,7),
                     (a,22+l,1,r,6),(a,22+l,11,r,5.7),(a,16+l,18,r*.92,5.6),
                     (a*.92,7+l,16,r*.95,4.95),(a*.77,5+l,9,r*.57,3.5)],across,6 if i<2 else 5)
    _loft(m,axis,[(4,-18,-3,6,6),(10,-12,4,8,7.5),(17,-4,10,8,8),
                 (21,3,16,7,7),(17,8,21,6.7,6),(13,12,23,6,5),(10,12,22,3,3)],
          V([0,.864,.503]),6,thumb=s)
