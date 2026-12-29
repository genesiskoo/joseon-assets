"""요철과 가까운 천의 겹침만 정점 색에 기록한다. 광원 방향은 넣지 않는다."""
import math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np

def patina(objects):
    positions=[]
    triangles=[]
    for obj in objects:
        count=len(positions)
        positions.extend([v.co.copy() for v in obj.data.vertices])
        triangles.extend(tuple(count+b for b in t.vertices) for t in obj.data.loop_triangles)
    bvh=BVHTree.FromPolygons(positions,triangles,all_triangles=True)
    # 사방에 균등한 띠 두 겹. 깊게 물리는 부분만 국소적으로 채도를 준다.
    def samples():
        for j in range(12):
            a=math.tau*j/12
            r=.951 if j%2 else .707
            yield (r*math.cos(a),r*math.sin(a),math.sqrt(1-r*r))
    shell=list(samples())
    for obj in objects:
        key=obj.name.split(' ')[0]
        geo=obj.data
        n=len(geo.vertices)
        color=np.ones((n,4),np.float32)
        dark=np.zeros(n)
        intensity={'Baji':.72,'Dopo':.79,'Jeogori':.79,'Sleeve':.89,'Hand':.8,
                   'Boot':.91,'Bracer':.8,'Goreum':.79,'Dae':.8,'Neck':.42}.get(key,0)
        if intensity:
            reach=.029 if key in ('Hand','Boot','Bracer','Goreum','Dae') else .064
            if key=='Hand':reach=.015
            for i,vert in enumerate(geo.vertices):
                axis=vert.normal.normalized()
                e=axis.orthogonal().normalized()
                f=axis.cross(e)
                pos=vert.co+axis*.00058
                hits=0
                for u,v,w in shell:
                    d=bvh.ray_cast(pos,e*u+f*v+axis*w,reach)[3]
                    if d is not None:
                        hits+=(1-d/reach)**1.52
                dark[i]=hits/len(shell)
            ed=np.empty(2*len(geo.edges),np.int32)
            geo.edges.foreach_get('vertices',ed)
            a,b=ed[0::2],ed[1::2]
            sm=np.bincount(ed,weights=dark[ed.reshape(-1,2)[:,::-1].ravel()],minlength=n)
            d=.74*dark+.26*sm/np.maximum(1,np.bincount(ed,minlength=n))
            d=intensity*np.minimum(.88,1.36*d)
            if key in ('Jeogori','Sleeve'):
                # 겨드랑이 안쪽의 정점이 어깨선의 밝기를 바꾸지 않게 한다.
                v=np.array([p.co.z for p in geo.vertices])
                d*=1-.62*np.clip((v-1.285)/.111,0,1)
            if key=='Hand':
                color[:,:3]-=d[:,None]*[.78,1,1.04]
            else:
                color[:,:3]-=d[:,None]*[1,.99,.925]
        layer=geo.color_attributes.new(name='Depth',type='BYTE_COLOR',domain='POINT')
        layer.data.foreach_set('color',color.ravel())
        geo.color_attributes.active_color=layer
        geo.update()
