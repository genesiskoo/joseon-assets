from check import *
sys.exit(launch('live',['--fixed-fps','60','-s',str(R/'scripts/live.gd'),'--','--dir='+R.as_posix()],360))
