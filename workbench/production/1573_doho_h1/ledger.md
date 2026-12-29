# 도호 H1 원화 독립 조형 · #1573

2026-12-29 · 미승인 · 자료관 `card1573-doho-h1-blender` · 게임 미연결

모델링 바이블 §4 캐릭터. PD 요청 범위의 GPT-6.3 Astra + Blender MCP 제작 실험. 신규 유료 생성 0회, Tripo 사용료 0. 게임용 상한은 15,000삼각형, 색상·노멀 1024, ORM 512다. 기존 게임과 정식 제작 정책은 유지한다.

## 보기

`index.html`을 열면 G 원화 옆에 모델이 나온다. **원화 자세 → 게임 시안 → 기존 Tripo**로 전환해 전신, 얼굴, 옆면, 뒷면과 게임 각도를 비교한다. 게임 시안의 기본 자세는 T자다. 동작 선택에서 대기와 걷기를 재생할 수 있다.

`export/hero.blend`는 어깨에 칼을 얹은 자세의 편집용 원본이다. 갓, 머리, 옷, 칼집 등 33개 메시를 따로 편집할 수 있다. `export/doho_h1.blend`는 한 몸에 뼈 25개를 연결한 게임 시험용이다. 텍스처는 파일에 들어 있으며 F12로 촬영할 수 있다. 각 GLB에서 촬영용 조명과 카메라는 빠진다.

## 원화와 조형

승인 H1 판 왼쪽과 #997 도호 전신을 외형 기준으로, #1278 G 키아트를 표정·구도·색 기준으로 삼았다. T자 정면·왼쪽·후면 그림은 구조 참고용이다. 가려진 부분의 깊이와 손가락은 조형자의 해석이다. 자료관 references에 원본 파일과 해시를 기록했다.

1. Astra가 Python으로 몸의 단면과 옷의 곡면을 정의했다. 겹친 도포는 폭마다 주름과 바람 방향을 달리하고, 갓끈, 구슬, 머리카락과 장화 끈을 별도로 만들었다. 눈매와 입꼬리, 천의 문양은 코드로 만든 UV 색상표에 넣었다.
2. Blender 5.3 전용 프로세스에서 로컬 MCP의 `execute_blender_code`로 제작 코드를 실행했다. Cycles 렌더를 보며 손과 소매, 칼집, 끈의 곡선과 옷의 관통을 고쳤다. [Blender MCP](https://github.com/ahujasid/mcp-for-blender) · [코드 실행 도구](https://github.com/ahujasid/mcp-for-blender/blob/main/src/blender_mcp/server.py)
3. `Mesh.from_pydata`와 `validate`로 메시를 만들고 검사했다. Principled BSDF 기본색에 그림 한 장을 연결해 glTF로 내보냈다. [Mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html) · [glTF 2.0](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)

고정 자세를 단순 감면하면 구부러진 소매와 쥔 손이 게임의 기준 자세에 남는다. 그래서 두 벌은 얼굴·옷의 조형 함수를 공유하고 팔과 옷자락을 포즈별로 새로 만들었다. Tripo와 #1571의 형상·가중치·동작·텍스처는 제작에 쓰지 않았다. 기존 도호는 별도 비교 촬영과 뷰어에서만 불러온다.

## 결과

| 대상 | 삼각형 | GLB 정점 | 재질 | 텍스처 | 뼈 / 동작 | 바이트 |
|---|---:|---:|---:|---|---|---:|
| 원화 자세 | 106,896 | 70,487 | 3 | 색상 2048 | 고정 | 6,878,132 |
| 게임 시안 | 14,084 | 9,544 | 1 | 색상 1024 | 25 / 2 | 1,888,788 |
| 현재 도호 | 11,999 | 9,860 | 1 | 색상 1024, 노멀 256, ORM 1024 | 83 / 17 | 2,553,256 |

눈동자와 입꼬리, 머리카락과 갓의 경계, 동정과 매듭이 선명해졌다. 위에서 보면 두 얼굴 모두 갓에 가려져 옷의 폭과 띠가 큰 차이다. 기존 도호는 소매 주름과 장화 가죽의 질감이 자연스럽고 전투 동작을 갖췄다. 새 게임 시안은 손과 옷이 단순하고 전투 연결이 없다. 삼각형은 17.4% 늘었고 파일은 26.0% 줄었다. 동작과 재질 수록 범위가 달라 FPS 개선 여부는 알 수 없다.

Godot 4.7.2 모델 규격과 외형 검사 통과. 키 1.70m, 밝기 0.259, 채도 0.345, 대비 0.175. 대기 3.2초와 걷기 1.2초를 새로 만들었다. 두 GLB 모두 영면적 삼각형과 UV 범위 이탈 0개. 걷기 37프레임은 골반 움직임을 보정해 원화 y 580~820, |x| 56~257 구역에서 첫 적중면을 검사했다. 앞뒤 각 2,359,598개 유효 표본에서 바지 노출은 0건이다. 측면과 전투 자세는 검증 범위 밖이다.

자료관 정본의 선행 해시·크기 불일치 92건은 전후 목록이 같았다. 새 본체, 사진과 요청 기록은 SHA-256을 별도로 대조했다.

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
blender -b --factory-startup --disable-autoexec -P scripts/compare.py -- $g export/doho_h1.glb
python view/viewer.py export/hero.glb export/doho_h1.glb $art index.html --tripo $g
```
