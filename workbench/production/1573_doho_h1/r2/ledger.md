# 도호 H1 원화 조형 2차 · #1573

2026-12-29 · 외형 개선안 ① · 미승인 · 자료관 `card1573-doho-h1-blender-r2` · 게임 미연결

모델링 바이블 §4 캐릭터. PD 지정 실험으로 Astra가 작성한 1차 조형 코드를 Blender MCP로 수정하고 조형·검수했다. 신규 유료 생성 0회, Tripo 비용 0. 게임용 상한은 15,000삼각형, 색상·노멀 1024, ORM 512다. 기존 제작 정책과 게임은 유지한다.

## 기준과 결과

H1 승인판 왼쪽과 #997 도호 전신, #1278 G의 검을 어깨에 올린 모습을 기준으로 했다. 정면·좌측·후면 T자 그림에서 옷의 구조를 확인하고 가려진 곳은 추정했다. 기존 Tripo 자산의 메시·그림·뼈는 사용하지 않았다. 기존 게임 GLB는 비교와 검수에만 썼다.

`index.html`에서 원화 G 옆에 1·2차 원화 자세, 1·2차 게임 시안과 Tripo를 번갈아 표시한다. 손과 소매, 장화는 확대 구도로 확인한다. `vis`의 세 칸은 왼쪽부터 Tripo, 1차, 2차다. 두 칸은 1차와 2차다. 각 GLB를 동일한 직교 카메라와 조명으로 촬영했다.

- 팔꿈치와 겨드랑이에서 비스듬히 접히는 소매, 띠 아래로 펼쳐지는 옷자락, 장화 위에 고이는 바지를 조형했다. 천의 골마다 가까운 표면에 가려지는 정도에 따라 음영을 조절했다.
- 엄지를 나머지 손가락과 마주 보게 놓고, 검과 칼집의 두께에 맞춰 손가락 마디와 손톱을 다듬었다. 게임 시안은 손가락이 각져 보이는 곳이 남아 있다.
- 발등의 꺾임, 코와 뒤축, 밑창, 교차 끈과 매듭, 솔기를 분리해 장화 구조가 잘 읽힌다. Tripo의 가죽 마모와 겨드랑이 안쪽의 연속적인 주름은 더 자연스럽다.

## 두 모델과 비용

원화 자세는 검을 쥔 모양과 도포의 흐름을 가까이에서 보존하고, 게임용은 움직임과 삼각형 한도를 확인하기 위해 분리했다. 원화 자세 전체를 단순화하면 손과 칼이 붙은 상태로 굳어 걷기 검수에 맞지 않는다. `export/hero.blend`와 GLB는 고정 자세 196,104삼각형, 119,198정점, 2048 색상, 재질 3개, GLB 9,850,896바이트다. `export/doho_h1.blend`와 GLB는 키 1.70m의 리깅한 중립 자세다.

| 게임용 | 삼각형 | GLB 정점 | 표면 | 텍스처 | 뼈 / 동작 | GLB 바이트 |
|---|---:|---:|---:|---|---:|---:|
| Tripo 기반 기존 | 11,999 | 9,860 | 1 | 색상 1024, 노멀 256, ORM 1024 | 83 / 17 | 2,553,256 |
| Astra 1차 | 14,084 | 9,544 | 1 | 색상 1024 | 25 / 2 | 1,888,788 |
| Astra 2차 | 14,956 | 10,307 | 1 | 색상 1024, 거칠기·금속성 512 | 25 / 2 | 2,098,608 |

2차는 1차보다 872삼각형, 기존보다 2,957삼각형 늘었다. 대기 3.2초와 제자리 걷기 1.2초를 포함한다. 전투 동작은 아직 없다. 동작과 재질 범위가 달라 파일 크기로 FPS를 판단할 수 없다.

Godot 4.7.2 모델과 외형 검사 통과. 밝기 0.259, 채도 0.317, 대비 0.168. GLB 두 벌 모두 영면적 삼각형과 UV 범위 이탈 0개. 걷기 37프레임에서 골반 이동을 보정하고 팔을 제외한 앞뒤 옷자락을 검사했다. 원화 좌표 y 580~820, |x| 56~257의 앞뒤 각 2,342,308개 유효 표본에서 바지가 먼저 보인 경우는 0건이다. 측면과 전투 자세는 검증 범위 밖이다.

자료관 기존 해시·크기 불일치 92건은 등록 전후 목록이 같다. 새 파일 3개의 해시를 별도로 대조했다.

## 재현

묶음을 별도 폴더에 풀고 사본에서 실행한다. 같은 이름의 출력은 다시 쓴다. Python은 NumPy 1.26.4, SciPy 1.15.3, Pillow 10.4.0을 사용했다. `blender`는 Blender 5.3.0 실행 파일 경로로 바꿀 수 있다.

```powershell
python scripts/pigment.py
blender --factory-startup --background --offline-mode --disable-autoexec --python-exit-code 1 -P bridge/offline.py
python bench/verify.py -o bench/verification.json
blender -b --factory-startup --disable-autoexec export/doho_h1.blend --python-exit-code 1 -P bench/drape.py
blender -b --factory-startup --disable-autoexec export/hero.blend -P scripts/studio.py -- vis back paper keyart upper
blender -b --factory-startup --disable-autoexec export/doho_h1.blend -P scripts/studio.py -- vis doho
```

MCP 편집에는 mcp-for-blender 2.7.0과 Python MCP SDK 1.30.0 환경을 썼다. 별도 Blender에 `bridge/bootstrap.py`를 실행하고 패키지의 `blender_mcp/bundled/addon.py` 위치를 -- 뒤에 전달했다. 로컬 127.0.0.1의 19871 포트에만 연결했다. `bridge/mcp_call.py`에 build.py를 인자로 주어 조형하고 종료 시 close.py를 호출했다. 위의 독립 재현 명령은 이 세션 없이도 같은 제작 코드를 사용한다. 빈 장면에서 두 GLB를 다시 생성해 배포본과 바이트 단위로 일치함을 확인했다.

뷰어는 오프라인에서 바로 열린다. 재조립하려면 `view`에서 Node 22로 `npm ci`, `node build.mjs`, `node test.mjs`를 실행한 뒤 루트에서 아래 명령을 쓴다.

```powershell
$g='C:/workspace/joseon/assets/models/doho/doho.glb'
$art='C:/workspace/joseon-assets/workbench/production/1278_tone_t1/r3/doho_G.png'
$prev='C:/workspace/joseon-assets/workbench/production/1573_doho_h1/export'
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/plates.py -- $g $prev
python view/viewer.py export/hero.glb export/doho_h1.glb $art index.html --tripo $g --previous "$prev/hero.glb" "$prev/doho_h1.glb"
```
