import pathlib, subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1]
with open(R/'raw/blender.log','wb') as f:
    p=subprocess.run(['E:/SteamLibrary/steamapps/common/Blender/blender.exe','--background','--factory-startup','--disable-autoexec','--python-exit-code','3','--python',str(R/'scripts/glb_scan.py')],cwd='C:/workspace/joseon',stdout=f,stderr=subprocess.STDOUT,timeout=1200,creationflags=0x08000000)
sys.exit(p.returncode)
