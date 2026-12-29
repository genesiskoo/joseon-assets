"""MCP를 쓰지 않는 재현 전용 실행기. 비어 있는 별도 Blender에서만 사용한다."""
from pathlib import Path
import sys
import runpy
import bpy

if not (bpy.app.background and '--factory-startup' in sys.argv and not bpy.data.filepath):
    raise RuntimeError('저장된 장면이 없는 --background --factory-startup 전용')
bpy.context.scene.name="H1_Studio_1573"
bpy.context.scene["studio"]="H1_1573"
bpy.context.preferences.filepaths.save_version=0
runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/build.py'),run_name='__main__')
