"""원화 기준의 시험용 뼈대. T자 휴식 자세와 순환하는 호흡을 제공한다."""
import bpy,math
from mathutils import Quaternion, Vector
from workshop import world, T

def bind(objects):
    ctx=bpy.context
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    ctx.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    skin=ctx.object
    skin.name=skin.data.name='Doho_H1'
    data=bpy.data.armatures.new('Doho · H1')
    rig=bpy.data.objects.new('H1_Rig',data)
    ctx.collection.objects.link(rig)
    ctx.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,a,b,parent=None):
        eb=data.edit_bones.new(name)
        eb.head,eb.tail=world(a),world(b)
        if parent:
            eb.parent=data.edit_bones[parent]
            if (eb.head-eb.parent.tail).length<.00001:eb.use_connect=True
    bone('Hips',(0,617,0),(0,515,0))
    bone('Spine',(0,515,0),(0,403,0),'Hips')
    bone('Chest',(0,403,0),(0,290,0),'Spine')
    bone('Neck',(0,290,0),(0,238,0),'Chest')
    bone('Head',(0,238,0),(0,139,0),'Neck')
    bone('Hair01',(0,189,-60),(0,287,-94),'Head')
    bone('Hair02',(0,287,-94),(0,400,-115),'Hair01')
    for s,side in [(1,'.L'),(-1,'.R')]:
        bone('Thigh'+side,(s*60,620,0),(s*94,938,8),'Hips')
        bone('Calf'+side,(s*94,938,8),(s*131,1340,0),'Thigh'+side)
        bone('Foot'+side,(s*131,1340,0),(s*155,1407,127),'Calf'+side)
        bone('Upper'+side,(s*128,348,0),(s*245,355,0),'Chest')
        bone('Fore'+side,(s*245,355,0),(s*431,357,0),'Upper'+side)
        bone('Hand'+side,(s*431,357,0),(s*490,359,0),'Fore'+side)
        bone('Sleeve'+side,(s*290,364,0),(s*290,543,0),'Fore'+side)
        bone('Hem'+side,(s*73,551,10),(s*188,949,42),'Hips')
    bone('Ribbon1',(-25,524,91),(-149,670,124),'Hips')
    bone('Ribbon2',(-149,670,124),(-235,900,30),'Ribbon1')
    bpy.ops.object.mode_set(mode='OBJECT')
    assert set(g.name for g in skin.vertex_groups)<=set(data.bones.keys()),list(skin.vertex_groups.keys())
    skin.parent=rig
    skin.modifiers.new('Doho','ARMATURE').object=rig
    scene=ctx.scene
    scene.frame_start,scene.frame_end=1,97
    X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
    def key(name,axis,angle):
        pb=rig.pose.bones[name]
        pb.rotation_mode='QUATERNION'
        q=data.bones[name].matrix_local.to_quaternion()
        pb.rotation_quaternion=q.inverted() @ Quaternion(axis,angle) @ q
        pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=name)
    for f in range(1,98,6):
        t=(f-1)/96*T
        k=math.sin(t)
        key('Spine',X,-.013*k)
        key('Chest',X,-.021*k)
        key('Neck',X,.019*k)
        key('Head',Z,-.097+.019*math.sin(t-.8))
        key('Hair01',X,.052*math.sin(t-.6))
        key('Hair02',Y,.066*math.sin(t-1))
        key('Ribbon1',Y,.052*math.sin(t-1.6))
        key('Ribbon2',Y,.107*math.sin(t-2.1))
        for s,side in [(1,'.L'),(-1,'.R')]:
            key('Upper'+side,Y,s*(.83-.017*k))
            key('Fore'+side,Z,-s*(.29+.035*k))
            key('Sleeve'+side,Y,-s*(.60+.022*math.sin(t-.9)))
            key('Hem'+side,Y,.022*math.sin(t-1.2*s))
    idle=rig.animation_data.action
    idle.name='Idle'
    idle.use_fake_user=True
    rig.animation_data.action=None
    # 원화 몸에 맞춘 제자리 걸음. 발의 앞뒤 궤적과 높이를 정한 뒤 두 링크의 각도를 구한다.
    from math import sin,cos,acos,hypot,atan2,pi
    for f in range(1,38):
        t=(f-1)/36*T
        k=cos(t)
        hips=rig.pose.bones['Hips']
        drop=29+14*cos(2*t-.44)
        hips.location=data.bones['Hips'].matrix_local.to_quaternion().inverted() @ Vector(
            (sin(t)*.024,0,-.00125554*drop))
        hips.keyframe_insert(data_path='location',frame=f,group='Hips')
        key('Spine',X,.033+.015*sin(2*t))
        key('Chest',Z,-.062*k)
        key('Neck',X,-.038)
        key('Head',Z,.061*k)
        key('Hair01',X,-.078+.065*sin(2*t-.6))
        key('Hair02',Y,.07*sin(t-1))
        key('Ribbon1',X,-.25+.085*sin(2*t-1.6))
        key('Ribbon2',Y,.129*sin(t-1))
        for s,side in [(1,'.L'),(-1,'.R')]:
            phase=((f-1)/36+(0 if s==1 else .5))%1
            p=max(0,phase*2-1)
            forward=178*(1-4*phase) if phase<.5 else -178*cos(pi*p)
            rise=68*sin(pi*p)**2
            pitch=.235*sin(pi*p*2)*sin(pi*p)
            length=hypot(forward,720-drop-rise)
            a,b=318,402
            bend=acos(min(1.,(length*length-a*a-b*b)/(2*a*b)))
            thigh=-atan2(forward,720-drop-rise)-atan2(b*sin(bend),a+b*cos(bend))
            key('Thigh'+side,X,thigh)
            key('Calf'+side,X,bend)
            key('Foot'+side,X,pitch-bend-thigh)
            key('Hem'+side,X,-.218*s*k-.066)
            key('Upper'+side,Y,s*(.978+.028*sin(t)))
            key('Fore'+side,Z,-s*(.243-.33*s*k))
            key('Sleeve'+side,Y,-s*(.68+.045*sin(t-.9)))
    walk=rig.animation_data.action
    walk.name='Walk'
    walk.use_fake_user=True
    rig.animation_data.action=idle
    scene.frame_set(1)
    return rig
