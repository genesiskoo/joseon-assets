"""Start the bundled MCP add-on in this disposable, offline Blender process only."""
import bpy, importlib.util, os, sys
from pathlib import Path
addon=Path(sys.argv[sys.argv.index('--')+1])
spec=importlib.util.spec_from_file_location("h1_mcp",addon)
module=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=module
spec.loader.exec_module(module)
bpy.context.scene.name="H1_Studio_1573"
bpy.context.scene["studio"]="H1_1573"
bpy.context.preferences.filepaths.save_version=0
srv=module.BlenderMCPServer(host='127.0.0.1',port=19871)
bpy.types.blendermcp_server=srv
srv.start()
print("H1 MCP", bpy.app.version_string, srv.running, flush=True)
