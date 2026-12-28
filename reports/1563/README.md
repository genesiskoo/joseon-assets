# #1563 · 조선헌터스 동작 점검 (2026-12-28)

야차 보정을 본진에 합친 뒤 검사했다. 동작 목록의 기준은 게임 f92503027, 마지막 시나리오 16개와 기본 검사 8개의 기준은 ad7a49d05다. 두 버전의 모델·적 정의 및 모델 자산은 같다. 이번 점검에서는 추가로 동작을 수정하지 않았다.

이 PC에서는 C:/workspace/joseon-assets/reports/1563/index.html을 연다. 검색창에서 모델과 동작을 고르면 같은 구도의 사진 5장이 나온다. 반복 동작은 경계 직전 2장, 직후 2장, 중간 1장 순이다. 455개를 모두 측정하고 촬영했으며 이상 후보 중 21개 사진 묶음은 별도 검토자가 눈으로 확인했다. 전 동작을 처음부터 끝까지 육안으로 감상한 결과는 아니다.

- [모델과 동작별 결과](clips.csv) · [원본 연결](data/source_inventory.csv) · [원본 반복 경계](data/original-loops.csv)
- [걷기와 추격](data/gait_steady.csv) · [실제 장착 무기 전환](transitions.csv) · [스킬 연결](data/spell_routes.csv) · [적 기본 공격 시간](windup.csv)
- [게임 검사 16개](data/scenarios.csv) · [로컬 근거 파일 위치·바이트·SHA256](evidence.csv)

## 먼저 볼 동작

1. 두억시니 slam은 1.20초 피해 시점에 오른주먹이 바닥 아래 18.83cm, 1.25초에 39.84cm다. 보통 공격도 왼손이 피해 시점에 4.75cm 잠긴다. 야차처럼 타격 시각을 고정한 채 손 표면을 맞추고 팔꿈치 궤적을 다시 보는 순서를 권한다. 대조군인 야차는 두 손 높이가 −0.013cm, +0.129cm이고 0.10초 유지 구간의 최대 절댓값은 0.217cm다.
2. 각시귀신과 의녀귀는 대기 동작이 다시 시작될 때 오른쪽 아래팔이 1/60초에 각각 77.48°, 33.92° 돌아간다. 홀린 무녀를 포함한 세 모델의 달리기도 경계에서 약 26°가 튄다. 실제로 선택되는 걷기와 달리기, 강제 재생을 구분한다.
3. 불가사리 nose는 0.70초 타격 뒤 0.87초에 가슴 쪽 정점이 60.89cm 잠기고 머리가 잘려 보인다. 묵은거미는 사망과 공격 때 머리와 다리 사이에 얇은 삼각형이 늘어난다. 각각 자세와 스킨 가중치를 우선 확인한다.
4. 평지 정속 44조합에서 걷기 4건(목표 5cm/s), 추격 6건(목표 10cm/s)이 초과했다. 추격은 홀린 무녀, 구미호 전투형, 각시귀신, 의녀귀, 홀린 여창, 감염된 달래다. 각시귀신은 추격 속도 2.80이 달리기 전환점 2.871에 못 미친다. 이동 속도와 동작 선택을 함께 확인해야 한다.
5. 귀새가 공용 귀환부나 가방 벽력부를 쓰는 경로에서 기본 cast 동작이 없다. 효과는 별도 경로로 발동할 수 있다. 액티브 34개 중 32개는 연결 파일이 있고 축지법과 그림 속 숨기는 코드 연출이다.

## 검사 기준과 한계

- 게임 자산 GLB 445개 중 동작을 담은 40개의 내장 동작 304개를 Blender에서 따로 검사했다. 원본 105개 반복 후보 중 12개가 양 끝 회전 3° 또는 골반 거리 1cm를 넘었다. 원본을 공유하거나 외부 파일로 바꾸는 경우가 있어 최종 판정은 Godot에 연결한 뒤 실제로 경계를 통과한 154개를 기준으로 삼았다.
- 모델 정의 61개 중 54개에 클립이 있다. 공유 모델까지 펼친 406건 중 20건을 교체하고 49건을 추가했다. 별도 파일 59개가 69곳에 쓰인다. 최종 455건에는 직접 참조가 확인되지 않은 4개 모델의 25건도 들어 있다. 도호 slash_sweep·slash_rise·slash_cleave, 귀새 skill_lunge도 보관 동작으로 포함했다. 파일 없는 7개는 부유 5개와 마디 추종 2개로 나눠 검사했다. 타일 키트 2개와 시험 전용 파일은 제외했다.
- 선언 목록과 실제 ActorVisual의 동작 이름을 대조했다. 뼈 연결 오류, 빈 트랙, 잘못된 값, 가중치 없는 정점을 검사했다. 60Hz에 타격·접지 시각을 더해 76,779개 자세의 스킨 표면을 계산했다. 기존 뼈의 위치만으로는 주먹의 두께나 옷의 늘어남을 판정하기 어렵다. 부위는 정점에 가장 큰 영향을 주는 뼈로 나눴다. 도호와 귀새의 54개 동작은 옷과 머리카락의 물리를 켜고 끈 두 번씩 측정했다.
- 보행은 적 42종의 44조합을 두 속도로 6초씩 재생하고 디딤 가운데 60%의 수평 이동을 쟀다. 첫 0.25초 제외 값은 gallery_slip, 첫 1초를 뺀 판정값은 slip이다. 초과 대상은 같다. 경사·충돌·회전은 제외했다.
- 9개 모델의 실무기 전환 52개 중 강제 재생 18개가 비교선을 넘었다. 이미 판정된 항목과 실제로 노출되지 않는 전환을 구분했다. 강제 재생 초과 횟수를 실전 결함 수로 해석하지 않는다. 평타 연결의 최대 차이는 도호 3.41°, 귀새 0°로 기준 15° 안이다.
- 2D 시트 39장 1,641프레임은 격자 크기·투명도·연속 중복을 확인했다. 첫 칸이 투명한 2곳과 반복 전환 12곳은 연출 의도일 수 있다. 시간 변수를 쓰는 셰이더 10개는 목록만 확인했다. 모든 동작 사이의 조합이나 모든 게임 상태를 검사한 것은 아니다.
- 시나리오 16개 449개 검사 통과. 다른 카드가 합쳐지던 중 named_gaksi의 조명 함수 오류가 한 번 있었으며 최종 본진에서 16개를 함께 다시 통과했다. 원문은 raw/e2e_named_gaksi.log와 raw/scenarios_final.log에 있다. 자료관에서 야차·검은 야차 연결 갱신 전후의 기존 불일치 111건은 같다. 비교 결과는 data/catalogue-checks.json과 data/catalogue-yacha-check.json에 있다.

## 같은 PC에서 재현

보고서 폴더에 원본 측정값, 스크립트, 사진, 로그와 index.html을 보관한다. Git에는 검증 기록, 작은 표와 재현용 검사 도구를 남긴다. 최초 실패 로그와 자료관 대조 파일은 이 PC의 기존 기록이다. evidence.csv의 경로는 이 폴더를 기준으로 한다. 원본 목록은 f92503027에 고정되어 있다. Blender는 data/blender에 있는 측정값을 재사용한다. 다른 버전에 적용할 때는 별도 출력 위치에서 기준 버전과 건수 검증을 먼저 맞춘다. 아래는 Godot 4.7.2, Blender, Python(NumPy, SciPy, Pillow), PowerShell 7이 설치된 이 PC의 절차다. 재실행하면 같은 경로의 측정값과 사진을 갱신한다.

```powershell
Set-Location -LiteralPath C:/workspace/joseon
$r = 'C:/workspace/joseon-assets/reports/1563'
foreach ($folder in 'raw','shots','data') {
    New-Item -ItemType Directory -Path "$r/$folder" -Force | Out-Null
}
function Invoke-MotionReportStep([string]$step) {
    python -B -X utf8 "$r/scripts/$step.py" @args
    if ($LASTEXITCODE) { throw $step }
}
Invoke-MotionReportStep source_inventory
Invoke-MotionReportStep blender_runner
Invoke-MotionReportStep check scan
Invoke-MotionReportStep measure
Invoke-MotionReportStep live
Invoke-MotionReportStep storyboard
Invoke-MotionReportStep shoot
Invoke-MotionReportStep check_frames
Invoke-MotionReportStep gait
Invoke-MotionReportStep spell_routes
Invoke-MotionReportStep baseline *> "$r/raw/basic.log"
Invoke-MotionReportStep check weapons procs springs
Invoke-MotionReportStep extended
pwsh -NoProfile -File tools/test.ps1 -E2e -Scenario 'monster_motion_gallery,anim_commit,weapon_visibility,named_gaksi,gwisae_skills,heukrang_pounce,yeogung_attacks,female_float,nachalnyeo_attacks,footsteps,run_upright,skill_then_attack,attack_chain,long_body,serpent_models,talisman_throw' *> "$r/raw/scenarios_final.log"
if ($LASTEXITCODE) { throw 'e2e' }
Invoke-MotionReportStep build
Invoke-MotionReportStep verify  # 최초 실패 기록과 자료관 대조 파일까지 보관한 PC에서 실행
```
