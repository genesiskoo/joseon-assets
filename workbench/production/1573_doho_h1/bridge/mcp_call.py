"""Run with the MCP package's own Python. Only sends local project scripts."""
import os,sys,asyncio,pathlib,json
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp import ClientSession
root=pathlib.Path(__file__).resolve().parents[1]
bin=pathlib.Path(sys.executable).parent
async def main():
    env=dict(os.environ,DISABLE_TELEMETRY="1",BLENDER_MCP_DISABLE_TELEMETRY="1",BLENDERMCP_NO_UPDATE_CHECK="1",BLENDER_HOST="127.0.0.1",BLENDER_PORT="19871")
    cfg=StdioServerParameters(command=str(bin/"mcp-for-blender.exe"),args=["--host","127.0.0.1","--port","19871"],env=env)
    async with stdio_client(cfg) as (read,write):
        async with ClientSession(read,write) as client:
            info=await client.initialize()
            print("MCP",info.serverInfo.name,info.serverInfo.version)
            name=sys.argv[1]
            if name=='tools':
                print([t.name for t in (await client.list_tools()).tools])
                return
            data={}
            if name.endswith('.py'):
                target=(root/'scripts'/name).resolve()
                assert target.parent==root/'scripts' and target.is_file()
                data={'code':"import bpy,runpy\nassert bpy.context.scene.get('studio')=='H1_1573'\nrunpy.run_path("+repr(str(target))+", run_name='__main__')"}
                name="execute_blender_code"
            if name=="get_viewport_screenshot":
                data={'max_size':1100}
            resp=await client.call_tool(name,data)
            for part in resp.content:
                if part.type=="text": print(part.text[:3900])
                if part.type=="image":
                    import base64
                    (root/'vis'/'viewport.png').write_bytes(base64.b64decode(part.data))
            if resp.isError: raise RuntimeError(name)
asyncio.run(main())
