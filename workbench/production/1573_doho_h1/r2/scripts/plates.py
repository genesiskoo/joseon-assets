"""동일 직교 카메라와 조명에서 각 GLB를 따로 렌더해 Blender의 선형 색 공간에서 검수판을 만든다."""
import bpy
import numpy as np
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import studio
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out=root/'vis'
out.mkdir(exist_ok=True)
old=Path(args[1])
sources=[Path(args[0]),old/'doho_h1.glb',root/'export/doho_h1.glb',
         old/'hero.glb',root/'export/hero.glb']
# 항목 하나에 모델 번호, 칸의 가로·세로, 행별 시선·중심·폭을 지정한다.
plans={
 'compare':([0,1,2],424,592,[((0,-1,0),(0,0,.85),1.834)]),
 'key_pair':([3,4],636,868,[((.021,-1,.054),(-.02,0,.85),1.865)]),
 'hands':([3,4],636,347,[((.025,-1,.196),(-.295,-.137,1.411),.198),
                       ((.14,-1,.115),(.147,-.13,1.039),.212)]),
 'sleeve':([3,4],636,544,[((.04,-1,.05),(0,0,1.267),.892)]),
 'boots':([3,4],636,462,[((.085,-1,.075),(-.009,0,.244),.815)]),
 'game_detail':([0,1,2],424,329,[((-.43,-1,.34),(-.579,0,1.347),.193),
                                   ((.035,-1,.035),(.26,0,1.285),.514),
                                   ((.23,-1,.09),(0,0,.198),.63)]),
 'compare_iso':([0,1,2],424,535,[((1,-1,.99),(0,0,.85),1.919)])}
keys=sys.argv[sys.argv.index('--')+3:] or list(plans)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
studio.setup()
scene.cycles.samples=9
scene.render.image_settings.file_format='OPEN_EXR'
scene.render.image_settings.color_depth='16'
scene.render.image_settings.color_mode='RGBA'
sheets={}
for name in keys:
    ids,w,h,rows=plans[name]
    buf=np.empty((len(rows)*h+4*(len(rows)-1),len(ids)*w+4*(len(ids)-1),4),np.float32)
    buf[:]=(.075,.06,.047,1)
    sheets[name]=buf
with TemporaryDirectory(prefix='doho1573_') as temp:
    for k,path in enumerate(sources):
        if not any(k in plans[name][0] for name in keys):continue
        existing=set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        created=set(scene.objects)-existing
        for obj in created:
            if obj.type=='ARMATURE':obj.data.pose_position='REST'
            if obj.animation_data:obj.animation_data_clear()
        for name in keys:
            ids,w,h,rows=plans[name]
            if k not in ids:continue
            for ri,(eye,target,span) in enumerate(rows):
                studio.views[name]=(eye,target,span,w,h)
                studio.position(name)
                file=Path(temp)/f'{name}_{k}_{ri}.exr'
                scene.render.filepath=str(file)
                bpy.ops.render.render(write_still=True)
                # 같은 셰이더, 톤 매핑 및 렌즈를 공유한 렌더 버퍼를 픽셀 보간 없이 나란히 기록한다.
                frame=bpy.data.images.load(str(file))
                buf=np.empty(4*w*h,np.float32)
                frame.pixels.foreach_get(buf)
                bpy.data.images.remove(frame)
                l=ids.index(k)*(w+4)
                b=(len(rows)-ri-1)*(h+4)
                sheets[name][b:b+h,l:l+w]=buf.reshape(h,w,4)
        for obj in created:bpy.data.objects.remove(obj,do_unlink=True)
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=91
for name,buf in sheets.items():
    h,w,_=buf.shape
    sheet=bpy.data.images.new(name,width=w,height=h,float_buffer=True)
    sheet.pixels.foreach_set(buf.ravel())
    sheet.update()
    sheet.save_render(str(out/(name+'.jpg')),scene=scene)
    print(name,w,h)
