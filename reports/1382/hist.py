import re, json, sys
sys.stdout.reconfigure(encoding='utf-8')
cur = None
hist = {}
commits = []
for line in open('gitlog_glb.txt', encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    if line.startswith('@@'):
        h, d, s = line[2:].split('|', 2)
        cur = (h, d, s)
        commits.append(cur)
    elif line.endswith('.glb'):
        hist.setdefault(line, []).append(cur)
cnt = {}
for k, v in hist.items():
    for c in v:
        cnt[c[0]] = cnt.get(c[0], 0) + 1
for c in commits:
    print(c[0], c[1], cnt.get(c[0], 0), c[2][:170])
json.dump(hist, open('glb_hist.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
