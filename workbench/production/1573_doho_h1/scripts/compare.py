"""완성 GLB 두 개를 읽기만 한다. 왼쪽 기존, 오른쪽 신규. 원점·키·회전 보정 없음."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import studio
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
pairs=[]
for path in args[:2]:
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    imported=set(scene.objects)-before
    roots=[(o,o.location.copy()) for o in imported if o.parent is None]
    for ob in imported:
        if ob.type=='ARMATURE':ob.data.pose_position='REST'
        if ob.animation_data:ob.animation_data_clear()
    pairs.append(roots)
studio.setup()
for name,z,spread,w,h,span,view in [
        ('compare',.85,.717,1280,844,2.89,(0,-1,0)),
        ('portraits',1.478,.207,1280,786,.83,(0,-1,-.035)),
        ('compare_iso',.85,.71,1280,790,2.85,(1,-1,.99))]:
    right=Vector(view).cross(Vector((0,0,1))).normalized()
    for s,roots in zip((1,-1),pairs):
        for ob,origin in roots:
            ob.location=origin+s*spread*right
    studio.views[name]=(view,(0,0,z),span,w,h)
    studio.shoot(root/'vis',name)
