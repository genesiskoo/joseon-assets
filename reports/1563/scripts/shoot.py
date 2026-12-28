from check import *
extra=['--only='+sys.argv[1]] if len(sys.argv)>1 else []
si=subprocess.STARTUPINFO()
si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
si.wShowWindow=0
with open(R/'raw'/('preview.log' if extra else 'sheets.log'),'w',encoding='utf8') as f:
    rc=subprocess.run([G,'--path',str(P),'--windowed','--resolution','320x320','--disable-vsync','--fixed-fps','60','--log-file',str(R/'raw/sheets.engine.log'),'-s',str(R/'scripts/sheets.gd'),'--','--dir='+R.as_posix(),*extra],stdout=f,stderr=subprocess.STDOUT,timeout=(180 if extra else 1200),startupinfo=si,cwd=P)
sys.exit(rc.returncode)
