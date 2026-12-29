"""Blender MCP 실행 진입점. 별도 세션에서만 동작한다."""
import sys,os,importlib,bpy,contextlib,io,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
for name in ('workshop','pigment','robe','portrait','legs','sword','arms','skeleton','studio','surface','hands','boots'):
    sys.modules.pop(name,None)
from workshop import *
import portrait
output=root/'export'
output.mkdir(exist_ok=True)
assert bpy.context.scene.get('studio')=='H1_1573'
def reset():
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    for ob in list(bpy.context.scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
    for action in list(bpy.data.actions):bpy.data.actions.remove(action)
    for groups in (bpy.data.meshes,bpy.data.materials,bpy.data.armatures,bpy.data.images,bpy.data.actions,bpy.data.cameras,bpy.data.lights):
        for item in list(groups):
            if not item.users:groups.remove(item)

def create(hero):
    reset()
    tag='hero' if hero else 'doho_h1'
    m=Workshop(hero)
    portrait.sculpt(m)
    portrait.hat(m)
    import robe
    robe.doublet(m)
    robe.panels(m)
    robe.sash(m)
    robe.ornaments(m)
    if hero:
        import sword
        sword.weapons(m)
    import arms, legs
    arms.sleeves(m)
    legs.trousers(m)
    objects=m.realize(output)
    import surface
    surface.patina(objects)
    if hero:
        bpy.context.view_layer.objects.active=objects[0]
    else:
        import skeleton
        skeleton.bind(objects)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.scene.render.fps=30
    with contextlib.redirect_stdout(io.StringIO()):
        bpy.ops.export_scene.gltf(filepath=str(output/(tag+'.glb')),export_format='GLB',
            use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_animations=not hero,export_skins=not hero,
            export_image_format='AUTO',export_extras=False,export_frame_range=False,export_negative_frame='SLIDE',export_anim_slide_to_zero=True)
    bpy.ops.object.select_all(action='DESELECT')
    from mathutils import Euler
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='ORTHO'
            sp.region_3d.view_rotation=Euler((pi/2,0,0)).to_quaternion()
            sp.region_3d.view_distance=2.64
            sp.region_3d.view_location=(0,0,.85)
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='TEXTURE'
    import studio
    studio.setup()
    studio.position('keyart' if hero else 'doho')
    bpy.context.scene.render.filepath='//'+tag+'.jpg'
    bpy.ops.wm.save_as_mainfile(filepath=str(output/(tag+'.blend')),check_existing=False,compress=True)
    print('완료',tag,flush=True)

create(False)
create(True)
