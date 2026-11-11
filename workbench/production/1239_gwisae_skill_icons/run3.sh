#!/bin/bash
# #1239 귀새 아이콘 — 한 장씩, 실패하면 한 번 더. 인자 = A_gw_xxx …
C="$(cd "$(dirname "$0")" && pwd)"
HEAD="Use your built-in image generation tool to create ONE image and save it as a PNG in the current folder with the exact file name given below. Attach/use the provided reference images as described. Do not write code. Generate once, save the generated image at its FULL original size (do not resize or downscale it), and stop."
for job in "$@"; do
  D="$C/out/$job"; mkdir -p "$D"; cd "$D"
  cp "$C"/refs3/*.png .
  P="$HEAD
FILE NAME: $job.png

$(cat "$C/prompts/$job.txt")"
  for try in 1 2; do
    echo "=== $job try$try $(date +%T)"
    timeout 900 codex exec --skip-git-repo-check -s workspace-write -m gpt-5.6-sol -c service_tier=default "$P" -i 1_gwisae_g02.png -i 2_brush.png -i 3_slash.png -i 4_first_cut.png -i 5_fire_talisman.png > log$try.txt 2>&1
    [ -f "$job.png" ] && break
  done
  if [ -f "$job.png" ]; then cp "$job.png" "$C/raw/"; echo "$job OK"; else echo "$job MISSING"; tail -3 log2.txt; fi
done
echo "=== done $(date +%T)"
