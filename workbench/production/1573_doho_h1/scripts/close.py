"""이 카드의 임시 연결만 닫는다."""
import bpy
assert bpy.context.scene.get('studio')=='H1_1573'
def finish():
    bpy.types.blendermcp_server.stop()
    bpy.ops.wm.quit_blender()
bpy.app.timers.register(finish,first_interval=1.2)
