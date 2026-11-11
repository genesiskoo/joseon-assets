import json, re, pathlib, sys
G = pathlib.Path(sys.argv[1]); T = pathlib.Path(sys.argv[2])
ad = json.loads((G / "adopted.json").read_text(encoding="utf-8"))
t = T.read_text(encoding="utf-8")
n = 0
for sid, v in ad.items():
    t, k = re.subn(r'("%s": ")[0-9a-f]{64}(")' % sid, r'\g<1>%s\g<2>' % v["sha256"], t); n += k
T.write_text(t, encoding="utf-8", newline="\n")
print("patched", n)
