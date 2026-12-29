"""검수용 독립 렌더 장면. 카메라와 조명은 GLB에 포함하지 않는다."""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
def light(name,coords,color,power,size):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=color
    data.shape='DISK'
    data.size=size
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=coords
    obj.rotation_euler=(Vector((0,0,1.12))-obj.location).to_track_quat('-Z','Y').to_euler()

def setup():
    if scene.camera and scene.camera.name=='Studio':return
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.cycles.transparent_max_bounces=3
    scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=92
    scene.world.use_nodes=True
    node=scene.world.node_tree.nodes.get('Background')
    node.inputs['Color'].default_value=(.50,.477,.448,1)
    node.inputs['Strength'].default_value=.99
    light('Silk',(-2.4,-3.4,3.9),(1,.88,.76),215,2.5)
    light('Sky',(2.4,-2.2,1.82),(.66,.78,1),103,2.8)
    light('Silver',(1.3,1.65,2.52),(.75,.84,1),228,1.4)
    cam=bpy.data.objects.new('Studio',bpy.data.cameras.new('Ortho'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'

def paper():
    # 90도 원호로 이은 무광 스튜디오 바닥. 조명에 따라 위쪽으로 어두워진다.
    import math
    path=[(-10,-.0002),(.42,-.0002)]
    for j in range(1,41):
        angle=math.pi/2*j/40
        path.append((.42+1.05*math.sin(angle),1.05*(1-math.cos(angle))-.0002))
    path.append((1.47,7))
    geo=bpy.data.meshes.new('Hanji')
    geo.from_pydata([(x,y,z)for y,z in path for x in [-8,8]],[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(path)-1)])
    mat=bpy.data.materials.new('Hanji')
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.09
    bs.inputs['Roughness'].default_value=1.
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=187
    noise.inputs['Detail'].default_value=4
    tint=tree.nodes.new('ShaderNodeValToRGB')
    tint.color_ramp.elements[0].color=(.101,.073,.057,1)
    tint.color_ramp.elements[1].color=(.22,.171,.134,1)
    tree.links.new(noise.outputs[0],tint.inputs[0])
    tree.links.new(tint.outputs[0],bs.inputs['Base Color'])
    geo.materials.append(mat)
    for p in geo.polygons:p.use_smooth=True
    floor=bpy.data.objects.new('Hanji',geo)
    scene.collection.objects.link(floor)
    floor.hide_set(True)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.72
    bpy.data.lights['Sky'].energy=68
    bpy.data.lights['Silver'].energy=170
    scene.cycles.samples=18

views={
    'face':((.02,-1,.00),(0,0,1.505),.53,880,740),
    'upper':((.06,-1,-.015),(0,0,1.31),1.18,1040,835),
    'doho':((0,-1,0),(0,0,.85),1.88,840,1140),
    'keyart':((.021,-1,.054),(-.02,0,.85),1.865,1080,1490),
    'angle':((.60,-1,.13),(0,0,.85),1.905,870,1140),
    'back':((.32,1,.06),(0,0,.85),1.92,864,1120),
    'side':((1,-.02,0),(0,0,.85),1.92,780,1080),
    'iso':((1,-1,1),(0,0,.85),1.98,960,1024),
    'plain':((0,-1,0),(0,0,.85),1.92,888,1140),
}
def position(key):
    eye,center,span,w,h=views[key]
    cam=scene.camera
    cam.location=Vector(eye).normalized()*5+Vector(center)
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
def shoot(out,key):
    position(key)
    scene.render.filepath=str(out/(key+'.jpg'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    setup()
    for k in args[1:]:
        if k=='paper':paper()
        else:shoot(Path(args[0]),k)
