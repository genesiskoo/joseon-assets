from workshop import *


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
        def form(p,a,k):
            x,y,z=p
            t=unit((y-910)/212)
            crease=t*sin(6*a+sin(y/48)+k*.88)
            r=3.1*sin(a*7+k*.21)+1.65*cos(a*15-k*.52)+crease*6.1
            if H or y>941:r+=t*5.5*sin(3*a+1.47*k)
            dy=10*sin(a*3+k*.81)+cos(a*2.1)*11+8*crease
            if y>1182:dy*=unit((1228-y)/50)
            return (x+sin(a)*r,y+dy,z+cos(a)*r)
        dims=[(552,32,34),(612,45,48),(733,61,64),(872,74,83),(979,71,83),
            (1054,73,87),(1090,78,89),(1112,82,86),(1128,74,81),(1137,65,79),
            (1149,74,81),(1167,69,76),(1178,56,65),(1188,61,65),(1196,56,60),(1212,37,41),(1220,34,36)]
        m.lathe([(y,*center(y),w,d) for y,w,d in dims],'pant',36 if H else 20,form,True)
        m.group('Boot · '+side,skin)
        angle=s*(.37 if not H else (.33 if s>0 else .89))
        def local(p):
            x,y,z=p
            a,b=center(y)
            return V([a+x*cos(angle)+z*sin(angle),y,b+z*cos(angle)-x*sin(angle)])
        def turn(p,a,k):
            x,y,z=p
            if k<7:
                x+=sin(a)*cos(a*4+k*.72)*1.4
            if z>68:
                x*=1+.27*unit((z-68)/78)
            return local((x,y,z))
        shoe=[(1198,0,0,43,46),(1206,0,0,45,46),(1223,0,0,41,43),
              (1255,0,0,36,39),(1281,0,0,34,36),(1321,0,-2,30,35),
              (1333,0,-1,34,35),(1344,0,3,32,40),(1353,0,4,34,45),
              (1364,0,8,34,53),(1376,0,21,35,69),(1386,0,36,37,82),
              (1394,0,43,37,88),(1402,0,47,38,96),(1415,0,48,39,96),(1423,0,48,40,95)]
        m.lathe(shoe,'leather',26 if H else 14,turn,True)
        m.lathe([(1199,0,0,43,47),(1204,0,0,47,49),(1215,0,0,45,47),(1219,0,0,42,45)],'coal',22 if H else 12,turn)
        def lift(p,a,k):
            x,y,z=p
            return turn((x,y-6*unit((z-96)/54)-10*unit(1-abs(z-23)/39),z),a,k)
        m.lathe([(1416,0,47,40,97),(1420,0,47,42,98),(1426,0,47,42,98),
                (1436,0,47,40,96),(1437,0,46,35,91)],'sole',26 if H else 14,lift,True)
        m.lathe([(1417,0,-16,36,36),(1435,0,-16,36,36),(1437,0,-16,34,35)],'ebony',18 if H else 9,turn,True)
        for twist in (-1,1):
            points=[]
            for t in np.linspace(0,1,50 if H else 22):
                a=twist*(t*12.9+.13)+s*.35
                points.append(local(((47-12*t)*sin(a),1213+125*t,(51-12*t)*cos(a))))
            m.tube(points,2.9,'coal',7 if H else 4)
            if H:
                l=[local((s*22+twist*dx,y,z)) for dx,y,z in [(0,1216,45),(13,1208,46),(20,1210,44),
                             (21,1217,47),(12,1220,48),(1,1216,46),(7,1237,44),(14,1262+twist*7,43)]]
                m.tube(l,1.9,'coal',6)
                m.ball(l[-1],(2.4,4,2.4),'brass',6,3)
                m.tube([local((twist*x,y,z)) for x,y,z in [(31,1220,31),(28,1296,28),(22,1340,33),
                    (21,1361,47),(22,1375,78),(25,1394,117),(27,1415,128)]],1.1,'stitch',5)
        if H:
            for y,rw,rd,col in [(1209,47,49,'iron'),(1420,42,99,'honey'),(1426,42,99,'ink')]:
                points=[local((sin(a)*rw,y-3*cos(a),cos(a)*rd+(47 if y>1300 else 0))) for a in np.linspace(0,T,40)]
                m.tube(points,1.3,col,5,True)
            m.tube([local((33*sin(a),1391+19*sin(a)**2,107+21*cos(a)))for a in np.linspace(-1.6,1.6,22)],1.6,'ebony',6)
