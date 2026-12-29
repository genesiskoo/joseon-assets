"""배포 항목만 개별 지정한다."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
from json import dumps
d=Path(__file__).resolve().parent
names=['ledger.md','index.html','package.py']
names+=['export/'+x+s for x in ['hero','doho_h1'] for s in ['.blend','.glb']]
names+=['export/Ink_1024.png','export/Ink_2048.png','export/Finish_512.png']
names+=['vis/'+x+'.jpg' for x in ['keyart','upper','back','doho','compare','key_pair','hands','boots','sleeve','game_detail','compare_iso']]
names+=['logs/'+x+'.txt' for x in ['game_check','old_check','game_look']]
for folder in ['bridge','scripts','bench','view']:
    names+=[p.relative_to(d).as_posix() for p in sorted((d/folder).iterdir()) if p.is_file() and p.name!='probe.py' and p.suffix in ('.js','.mjs','.html','.py','.json')]
manifest={n:dict(bytes=(d/n).stat().st_size,sha256=sha256((d/n).read_bytes()).hexdigest()) for n in names}
index=d/'manifest.json'
index.write_text(dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
package=d/'Doho_H1_R2_1573.zip'
with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for n in names+['manifest.json']:z.write(d/n,n)
with ZipFile(package) as z:
    assert z.testzip() is None
    for n,info in manifest.items():assert sha256(z.read(n)).hexdigest()==info["sha256"]
print(len(names)+1,package.stat().st_size,sha256(package.read_bytes()).hexdigest())
