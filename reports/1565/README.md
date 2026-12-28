# #1565 · 두억시니부터 보정한 동작 검증

## 2026-12-29 본진 반영 · d87401482

게임에서 보정한 코드·모델·사진은 승인한 미리보기 94c38f327과 같다. 이전에 실패한 다섯 능골 셰이더 두 항목은 #1567 반영 후 등록 279개, 지문 84개를 모두 통과했다. 아래의 203/205는 미리보기 당시 기록이다.

- [병합 전 재검 표](landing/results.csv)에는 단위 시험 20개, 동작 검사 3개, 게임 시나리오 24개(1,226개 검사)의 결과가 있다. 본진 반영 후에는 셰이더 두 항목과 모델·주민·불가사리, 주먹·몸체·창끝 등 8개를 본진에서 다시 확인했다. 전부 통과했다.
- [자료관 변경 범위](landing/catalogue-delta.json)에는 정적 연결 84개와 개별 연결 19개의 대조 결과를 남겼다. 직접 보정된 캐릭터 연결은 20개다. 기존 오류 111건에서 92건으로 줄었고 새 오류는 없다. 촬영 기록 13개의 판정은 유지했다.
- 원본은 비공개 Google Drive의 `내 드라이브/JoseonHunters_raw/1565/1565-motion-94c38f327.zip`에 있다. 파일 245개와 내부 목록을 담은 261,191,882바이트 ZIP이다. SHA256은 `f9af4578509676227819dab552b8b5b6aed6faadd4867275ca3b306bddbaa378`이다. 같은 구조로 풀어 index.html을 열면 된다. 사진·영상과 아래 원문 로그 링크는 작업 PC 기준이다. 저장소에는 검증표와 파일 목록, 보고서 생성기만 남겼다.

## 승인 미리보기 기록

[34개 동작의 전후 비교](index.html) · [대표 7개 동작의 14초 영상](compare.mp4) · [전체 455개 동작](compare.csv) · [보행 88건](gait.csv) · [무기 전환 52건](weapon/all52.csv)

기준판은 게임 ad7a49d05와 [#1563의 측정 자료](../1563/README.md)다. 비교 화면은 로컬 브라우저에서 index.html을 열면 된다. 같은 시각을 왼쪽에 기존, 오른쪽에 보정으로 표시한다. 스페이스로 재생을 멈추고 방향키로 한 칸씩 이동한다. 전환 사진은 같은 시각을 골라 찍은 5장이다. 원본과 최종의 얼굴 방향과 무기 위치를 볼 수 있게 같은 카메라를 썼다.

## 실제로 바뀐 부분

[측정값](final/data/measurements.json)과 [실재생](final/data/live.json)으로 61개 모델 정의의 455개 동작, 76,779개 자세, 반복 경계 154개를 대조했다. 전체 길이와 타격 시각은 모두 그대로다. 뼈가 움직인 표본이 달라진 19개와 묵은거미의 가중치가 달라진 6개 외의 430개는 뼈 변환 표본이 같다. 7개 모델은 부유나 마디 추종을 코드로 처리한다. 전체 동작의 수치와 변경 후보의 화면을 확인했다. 전 동작의 모든 순간을 눈으로 판정했다는 의미는 아니다.

|대상|측정 기준|기존|보정|
|---|---|---:|---:|
|두억시니 강타|1.20초 피해 이후 0.10초간 오른주먹 최대 오차|39.837cm|0.030cm|
|두억시니 평타|0.60초 피해 이후 0.10초간 왼주먹 최대 오차|7.685cm|0.052cm|
|각시귀신·의녀귀·홀린 무녀|60Hz 대기 경계의 최대 관절 회전|77.48° · 33.92° · 10.75°|1.91° · 1.52° · 0.10°|
|세 모델 달리기|반복을 지나는 한 틱의 회전|25.89°|6.61°|
|불가사리 코 공격|몸이 바닥에 잠긴 깊이|60.89cm|1.19cm|
|묵은거미 공격·사망|화면상 최대 늘어남|33.74px · 57.69px|3.96px · 4.74px|
|보관 도깨비 걷기|반복 경계의 최대 회전과 위치 차이|17.24° · 52.60cm|1.67° · 2.93cm|
|홀린 여창 걷기|실제 창의 최저점|−27.52cm|+4.82cm|
|걷기·추격|평지 정속에서 미끄럼 기준 초과|4건 · 6건|0건 · 0건|
|무기 전환|보정한 12개의 기준 초과|12건|0건|
|귀새 공용 부적|귀환부·가방 벽력부|자세 생략|상체로 투척|

- 두억시니는 [기존](old.engine.log)과 [다섯 번째 보정](fittedfinalArm.engine.log)에서 발·주먹 표면을 검사했다. 타격 순간의 오차와 그 뒤 25개 시각을 포함한 최대 오차를 구별했다. [불가사리와 거미](mesh/ledger.md) · [보관 도깨비](dokkaebi/README.md) · [홀린 여창](spear/ledger.md)의 원인과 재현 방법은 별도로 남겼다. 창은 [기존 실패](spear/raw/floor_probe_before.log)와 [보정 통과](spear/raw/floor_probe.log)를 분리했다.
- 캐릭터의 실제 속도는 그대로다. 적 42종의 44조합에서 걷기 및 추격을 6초씩 재생했다. 첫 1초를 제외한 디딤 가운데 60%를 쟀다. 걷기 5cm/s, 추격 10cm/s 기준을 88건 모두 통과했다. 각시귀신은 실제 추격 속도에서 걷기 대신 달리기를 선택한다. 선회·경사·충돌은 이 표에서 제외했다. [발별 수치](gait/data/gait_bones.csv)
- 무기 전환 52개는 같은 0.05초 간격에서 46개가 기준 이내다. **초과 6개는 수치 그대로**다. 도호는 이동 중 칼을 칼집에 넣는다(3개). 광부는 평소 달리기에서 대기로 바꾸지 않는다(1개). 산적 몽둥이와 부적사 달리기→대기는 각각 #884에서 유지·보류한 항목이다(2개). 이번 보정 12개는 [전환 시작 시각도 60Hz로 옮긴 시험](weapon/final_dense.json)을 모두 통과했다. 보정한 일곱 모델의 나머지 30개와 [도호](weapon/doho_extra.json)·[광부](weapon/plague_miner_extra.json) 10개도 기존과 대조했다.
- 귀새는 부적 발동과 다음 입력을 늦추지 않는다. 전신 기술을 시작하면 투척 동작만 중단한다. 거꾸로 전신 기술 도중 귀환할 때에도 기존 기술 자세를 지킨다. [두 순서와 탈 바꿈 등 17개 검사](weapon/upper_green.log)를 통과했다. 투척 때 묶은 머리가 오른쪽으로 짧게 흔들리는 모습은 남아 있다.
- 각시귀신 달리기에서 경계를 제외한 틱당 최대 이동은 13.79→14.59cm로 5.8% 커졌다. 반복 경계를 포함한 한 주기 전체는 28.03→14.59cm로 감소했다. 반복 경계 회전은 1/60초 간격의 움직임이며 같은 시각의 첫 키·끝 키 차이와 구분한다.

## 동작과 게임 시험

보정본 94c38f327은 게임 시나리오 24개에서 검사 1,226개를 통과했다. [단위 시험 205개 중 203개 통과, 셰이더 2개 실패](unit_all.log).

- 단위 시험은 도중에 환경이 재연결되어 [첫 실행에서 통과한 151개](unit.log)를 제외한 [54개와 도구 자체 검사](unit_remaining.log)를 이어서 실행했다. 재개 사본은 도구 위치와 실행 목록만 바꿨다. 검사 기준은 원본 그대로며 205개 파일과 두 실행 결과의 이름이 중복이나 누락 없이 맞는다.
- 다섯 능골 관련 두 실패는 보정 전 본진 5bde16b1a에서도 재현했다. [셰이더 등록 검사](main_5bde16b1a_test_shader_bake.engine.log)에서 world/neunggol_steps.gd 등록이 누락됐고 [셰이더 비교](main_5bde16b1a_test_shader_fingerprint.engine.log)의 기준은 #1561 이전 상태다. [세 시점의 지면 코드 대조](shader_history.txt)에서 원본 길이는 f92503027 12,765자, 작업 기준 ad7a49d05 15,166자, 본진 5bde16b1a 15,169자다. 이번 카드에서는 지면 셰이더, 등록 목록, 시험 기준을 변경하지 않았다.
- [창 모드 게임 촬영](e2e_shots.log)은 두억시니 전투 21개, 불가사리 54개, 전투 시간표 96개를 통과했다. [자동 검사](regression.log)는 창 모드와 별도 실행이다. 불가사리처럼 프레임에 따라 검사 수가 조금 다른 시나리오가 있다.
- 클릭 이동은 [앞선 묶음 실행](scenarios_final.log)에서 한 차례 종점 오차가 0.725u였다(기준 0.05u). [단독 재검](path_smooth_1.log) 56개와 [최종 묶음](regression.log)에서 모두 통과했다. 원인은 확정하지 않았다.
- 불가사리 표준 단위 시험은 원본·보정판 각 90건 통과했다. 별도 진단에서만 강제한 `--fixed-fps 60`은 두 판 모두 공격 순서 3건을 실패했다. [원본 로그](mesh/raw/bulgasari_original_fixed60.log) · [보정 로그](mesh/raw/test_bulgasari_fixed60.log)
- 비교 화면은 34개 항목을 열고 재생·정지·프레임 이동과 폭 390px 레이아웃을 확인했다. [영상 검수](motion-review/REVIEW.md) 후 최종 MP4에서도 [8개 시각](render-review.jpg)을 추출해 대조했다. 1440×900, 30fps, 420프레임의 무음 영상이다.

## 이 PC에서 재검

Godot 4.7.2와 PowerShell 7을 쓰는 게임 작업 트리에서 아래 명령을 실행한다. 아래의 검사 도구는 게임 자산을 덮어쓰지 않는다. 도구별 재생 기록은 [전체 수집](final/raw/scan.log), [표면 계측](final/raw/measure.log), [실재생](final/raw/live.log), [보행](gait/raw/gait_run.log)에 있다.

```powershell
godot --headless -s res://tools/probes/dueoksini_contact.gd
godot --headless -s res://tools/probes/monster_skin.gd
godot --headless -s res://tools/probes/spear_walk.gd
pwsh -NoProfile -File tools/test.ps1 -Unit
pwsh -NoProfile -File tools/test.ps1 -E2e -Scenario "monster_motion_gallery,anim_commit,weapon_visibility,named_gaksi,gwisae_skills,heukrang_pounce,yeogung_attacks,female_float,nachalnyeo_attacks,footsteps,run_upright,skill_then_attack,attack_chain,long_body,serpent_models,talisman_throw,dueoksini_fight,boss_bulgasari,combat_timeline,portal_roundtrip,talisman_targeting,path_smooth,walk_audit,body_arts"
```

[보고서 생성기](report.py)는 이 폴더와 인접한 1563 폴더의 측정값을 사용한다. 기존 로그와 사진을 읽어 검증표와 화면을 다시 쓰므로 다른 판의 수치와 섞지 않는다. 바이너리·사진 묶음·영상과 임시 시험본은 이 PC의 보고서 폴더에만 보관한다. 게임 저장소에는 재검 도구, 보정 자산 및 대표 사진 여섯 장을 둔다.

[검증 파일과 SHA256](evidence.csv)
