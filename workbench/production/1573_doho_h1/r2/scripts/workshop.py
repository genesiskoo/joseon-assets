"""Blender 안에서 쓰는 도호 조형 도구. 단위는 정면 원화 좌표. x 오른쪽, y 아래, z 앞."""
import math
from math import pi, cos, sin
from collections import defaultdict
import numpy as np
from pigment import uv

K=1.70/(1437-83)
T=2*pi
V=lambda p:np.asarray(p,float)
def norm(p):
    return V(p)/max(1e-12,np.linalg.norm(p))

def world(p):
    x,y,z=p
    return (K*x,-K*z,K*(1437-y))

def unit(v):
    return min(1.,max(0.,v))

def chain(v,anchors):
    if v<=anchors[0][0]: return {anchors[0][1]:1.}
    for (a,i),(b,j) in zip(anchors,anchors[1:]):
        if v<=b:
            if i==j:return {i:1.}
            t=(v-a)/(b-a)
            return {i:1-t,j:t}
    return {anchors[-1][1]:1.}

def mix(a,b,t):
    t=unit(t)
    weights=defaultdict(float)
    for g,f in [(a,1-t),(b,t)]:
        if isinstance(g,str):g={g:1}
        for n,w in g.items():weights[n]+=f*w
    return dict(weights)

def spine(p):
    return chain(p[1],[(215,'Head'),(256,'Neck'),(316,'Chest'),(394,'Chest'),(453,'Spine'),(550,'Hips')])

def headmatrix(hero):
    if not hero: return np.eye(3)
    def rot(n,t):
        a=np.eye(3)
        i,j=n,(n+1)%3
        a[i,i]=a[j,j]=cos(t)
        a[i,j],a[j,i]=-sin(t),sin(t)
        return a
    return rot(0,-.286)@rot(2,-.258)@rot(1,.019)

def headpoint(p,hero):
    if not hero: return V(p)
    return (V(p)-[0,255,12])@headmatrix(hero).T+[-8,255,12]

def buildmaterial(path,tag,rough,metal=0):
    import bpy
    mat=bpy.data.materials.new(tag)
    mat.use_nodes=True
    mat.use_backface_culling=False
    tree=mat.node_tree
    shader=tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=rough
    shader.inputs["Metallic"].default_value=metal
    shader.inputs["Specular IOR Level"].default_value=.15
    paint=tree.nodes.new("ShaderNodeTexImage")
    paint.location=(-360,280)
    paint.image=bpy.data.images.load(str(path),check_existing=True)
    if not paint.image.packed_file: paint.image.pack()
    depth=tree.nodes.new('ShaderNodeVertexColor')
    depth.layer_name='Depth'
    depth.location=(-650,-130)
    paint.location=(-650,270)
    combine=tree.nodes.new('ShaderNodeMixRGB')
    combine.blend_type='MULTIPLY'
    combine.inputs[0].default_value=1
    combine.location=(-322,245)
    tree.links.new(paint.outputs[0],combine.inputs[1])
    tree.links.new(depth.outputs[0],combine.inputs[2])
    tree.links.new(combine.outputs[0],shader.inputs['Base Color'])
    if path.stem=='Ink_1024':
        props=tree.nodes.new("ShaderNodeTexImage")
        props.image=bpy.data.images.load(str(path.parent/'Finish_512.png'),check_existing=True)
        props.image.colorspace_settings.name='Non-Color'
        props.image.pack()
        props.location=(-700,-300)
        split=tree.nodes.new('ShaderNodeSeparateColor')
        split.mode='RGB'
        split.location=(-314,-283)
        tree.links.new(props.outputs[0],split.inputs[0])
        tree.links.new(split.outputs[1],shader.inputs['Roughness'])
        tree.links.new(split.outputs[2],shader.inputs['Metallic'])
    return mat


class Workshop:
    def __init__(self,hero):
        self.hero=hero
        self.parts={}
        self.group('Root')
        self.normal=lambda p:p

    def group(self,tag,skin='Hips',convert=None):
        self.part=self.parts.setdefault(tag,dict(v=[],f=[],wt=[],uv=[],mat=[]))
        self.rig=skin
        self.convert=convert

    def grid(self,rows,mat,wrap=False,flip=False,cap=False,paint=None,rig=None):
        p=np.asarray(rows,dtype=float)
        count,r,_=p.shape
        g=self.part
        if not self.hero:
            mat={'elbow':'navy','navy':'panel'}.get(mat,mat)
        start=len(g['v'])
        sk=self.rig if rig is None else rig
        for v in p.reshape(-1,3):
            g['v'].append(world(self.convert(v) if self.convert else v))
            sw=sk(v) if callable(sk) else sk
            g['wt'].append(sw if isinstance(sw,dict) else {sw:1.0})
        def add(corners,tc,reverse=False):
            if bool(flip)!=bool(reverse):corners,tc=corners[::-1],tc[::-1]
            g['f'].append(tuple(start+i*r+j%r for i,j in corners))
            g['uv'].extend([uv(mat,a,b) for a,b in tc])
            g['mat'].append(mat)
        last=r if wrap else r-1
        for i in range(count-1):
            for j in range(last):
                ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                tc=[(paint(p[k,l%r],l/last,k/(count-1)) if paint else (l/last,k/(count-1))) for k,l in ids]
                add(ids,tc)
        if cap:
            for i in [0,count-1]:
                add([(i,j) for j in range(r)],[(.5+.46*sin(T*j/r),.5+.46*cos(T*j/r)) for j in range(r)],i>0)

    def lathe(self,spec,mat,n=20,warp=None,cap=False,paint=None,flip=False):
        rows=[]
        for i,(y,x,z,w,d) in enumerate(spec):
            row=[]
            for j in range(n):
                a=T*(j/n-.5)
                p=V([x+sin(a)*w,y,z+cos(a)*d])
                row.append(warp(p,a,i) if warp else p)
            rows.append(row)
        self.grid(rows,mat,True,flip,cap,paint)

    def ball(self,center,radii,mat,n=8,k=4):
        x,y,z=center
        a,b,c=radii
        self.lathe([(y+b*sin(t),x,z,a*cos(t),c*cos(t)) for t in np.linspace(-1.44,1.44,k+1)],mat,n,cap=True)

    def tube(self,path,radii,mat,n=8,caps=False,ref=(0,0,1)):
        path=V(path)
        if self.hero and mat in ('lock','hair','ink','red','cord','knot','coal','brim') and len(path)>3 and not caps:
            def curve(a):
                pad=np.concatenate([[a[0]],a,[a[-1]]])
                v,w,x,y=pad[:-3],pad[1:-2],pad[2:-1],pad[3:]
                pieces=[.5*(2*w+(-v+x)*t+(2*v-5*w+4*x-y)*t*t+(-v+3*w-3*x+y)*t**3) for t in (0,.25,.5,.75)]
                return np.concatenate([np.stack(pieces,axis=1).reshape((-1,*a.shape[1:])),a[-1:]])
            if isinstance(radii,list): radii=curve(V(radii))
            path=curve(path)
        up=V(ref)
        rows=[]
        for i,(p,step) in enumerate(zip(path,np.gradient(path,axis=0))):
            axis=norm(step)
            if abs(np.dot(axis,up))>.997:
                up=V([1,0,0]) if abs(axis[0])<.90 else V([0,1,0])
            side=norm(np.cross(axis,up))
            up=norm(np.cross(side,axis))
            size=radii[i] if isinstance(radii,(list,np.ndarray)) else radii
            w,d=size if isinstance(size,(list,tuple,np.ndarray)) else (size,size)
            rows.append([p+side*w*sin(T*(j/n-.5))+up*d*cos(T*(j/n-.5)) for j in range(n)])
        self.grid(rows,mat,True,False,caps)

    def strip(self,path,widths,mat,bow=2.,roll=None,n=5,border=None):
        line=V(path)
        if self.hero and roll is not None and mat=='red':
            track=np.column_stack((line,widths,roll))
            pad=np.vstack((track[0],track,track[-1]))
            a,b,c,d=pad[:-3],pad[1:-2],pad[2:-1],pad[3:]
            smooth=[.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for t in np.arange(0,1,.125)]
            line,widths,roll=(lambda x:(x[:,:3],x[:,3],x[:,4]))(np.vstack((np.stack(smooth,1).reshape((-1,5)),track[-1])))
        rows=[]
        for i,(p,step,w) in enumerate(zip(line,np.gradient(line,axis=0),widths)):
            side=norm([step[1],-step[0],0])
            a=roll[i] if roll is not None else 0
            rows.append([p+side*t*w*cos(a)+[0,0,t*w*sin(a)+(1-t*t)*bow] for t in np.linspace(-1,1,n)])
        self.grid(rows,mat)
        if border:
            for idx in (0,-1):self.tube([row[idx] for row in rows],border[1],border[0],4)

    def realize(self,folder):
        import bpy
        label="H1" if self.hero else "Doho"
        file=folder/("Ink_2048.png" if self.hero else "Ink_1024.png")
        mats=[buildmaterial(file,label+' Ink',.81 if self.hero else .69)]
        if self.hero:
            mats+=[buildmaterial(file,label+' Gold',.32,.63),buildmaterial(file,label+' Lacquer',.413,.10)]
        metal={'brass','gold','iron','edge','steel','honey'}
        pearl={'jade','glint','pearl','black','leather','brim'}
        def slot(m):
            if not self.hero:return 0
            return 1 if m in metal else 2 if m in pearl else 0
        meshlist=[]
        def make(name,g):
            if not len(g['v']):return
            geo=bpy.data.meshes.new(name)
            geo.from_pydata(g['v'],[],g['f'])
            if geo.validate(verbose=False):raise RuntimeError(name+" 잘못된 면")
            geo.update()
            ob=bpy.data.objects.new(name,geo)
            bpy.context.collection.objects.link(ob)
            layer=geo.uv_layers.new(name='Pigment')
            layer.uv.foreach_set('vector',np.asarray(g['uv'],dtype='f').ravel())
            slots=[slot(m) for m in g['mat']]
            active=sorted(set(slots))
            for s in active:geo.materials.append(mats[s])
            for poly,sm in zip(geo.polygons,slots):
                poly.material_index=active.index(sm)
                poly.use_smooth=poly.loop_total==4
            if not self.hero:
                groups={}
                for vid,sw in enumerate(g['wt']):
                    sw={a:b for a,b in sw.items() if b>0.00001}
                    sw=dict(sorted(sw.items(),key=lambda kv:-kv[1])[:4])
                    total=sum(sw.values())
                    assert total>0
                    for key,f in sw.items():
                        if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                        groups[key].add([vid],f/total,'REPLACE')
            geo.calc_loop_triangles()
            meshlist.append(ob)
        sizes={}
        for name,g in self.parts.items():
            sizes[name]=sum(len(f)-2 for f in g['f'])
            make(name,g)
        print(label, '삼각형',sum(sizes.values()),sizes)
        return meshlist
