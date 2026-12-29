# 못골 공용 대기 보정 · #1575

[9명 한 번에 보기](vis/all.mp4) · [8초 화면](vis/all.jpg) · [보정 전](before.json) · [보정 뒤](after.json) · [촬영 시각 대조](timing.json)

왼쪽은 원본, 오른쪽은 보정본이다. 6~8초 사이에는 발이 옆으로 밀리는지, 14.42초 근처에서는 체중을 되돌릴 때 신발이 움직이는지 본다. 못골의 실제 배치와 조명을 썼다. 대기만 비교할 때는 거닐기와 도호를 바라보는 회전을 끄고 재생 위치를 0초로 맞췄다. 30fps로 460장씩 촬영했다. 나무와 풀을 피해 돌쇠 아범·순덕이네·갑돌·억쇠의 수평 카메라 방향을 바꿨고, 각 인물의 전후 방향은 동일하다.

| 인물 | 0.25초간 최대 미끄럼 전 → 후(mm) | 보정 후 한 주기 골반 이동 폭(cm) |
|---|---:|---:|
| [분이네](vis/Resident1.mp4) | 92.80 → 0.05 | 5.28 |
| [뒷집 할멈](vis/Resident2.mp4) | 40.25 → 0.00 | 3.89 |
| [돌쇠 아범](vis/Resident3.mp4) | 108.38 → 0.00 | 7.00 |
| [순덕이네](vis/Resident4.mp4) | 88.16 → 0.05 | 5.01 |
| [억대](vis/Resident5.mp4) | 103.22 → 0.00 | 6.67 |
| [막내 총각](vis/Resident6.mp4) | 103.22 → 0.00 | 6.67 |
| [갑돌](vis/gapdol.mp4) | 100.47 → 0.01 | 6.46 |
| [달래](vis/dallae.mp4) | 76.09 → 0.22 | 4.11 |
| [억쇠](vis/eoksoe.mp4) | 92.15 → 0.40 | 5.16 |

미끄럼은 밑창의 같은 한 점이 연속 16표본 동안 바닥 ±1cm에 머물 때 처음과 끝의 수평 거리다. 좌우 발 중 큰 값을 택했다. 0.00은 표시 정밀도 이내다. 한 주기 내내 밑창 중심이 움직인 폭은 9명 중 최대 0.43mm, 지면과 발별 최저점의 높이 차는 최대 0.92mm다. 자세에서 계산한 골반 움직임을 체중 이동의 지표로 썼다. 실제 하중은 측정하지 않았다.

## 재검사

게임 작업 트리에서 `godot --headless -s tools/bake_town_idle.gd`를 실행하면 각 리그의 원본 동작으로 8개 파일을 만든다. `godot --headless -s tests/test_npc_life.gd`로 걷기에서 대기로 돌아온 뒤의 발끝·발목과 골반 이동을 검사한다. 측정값만 확인할 때는 이 폴더에서 `python tools/compare.py --cached`를 쓴다. Python에 NumPy와 SciPy가 필요하다.

다시 측정하고 촬영할 때는 게임 작업 트리에서 아래 명령을 쓴다. 원본을 촬영하려고 게임 파일을 교체할 필요가 없다. 비교 시나리오가 인물의 모델 정의를 복제해 원본 동작을 재생한다. 결과는 로컬에 덮어쓴다. 영상 인코딩은 FFmpeg와 Windows 맑은 고딕, Consolas를 사용한다.

```powershell
$v = 'C:/workspace/joseon-assets/reports/1575/fix'
foreach ($stage in 'before','after') {
    $env:TOWN_IDLE_SOURCE = if ($stage -eq 'before') { '1' } else { '0' }
    foreach ($tag in 'first','late') {
        $env:TOWN_IDLE_LATE = if ($tag -eq 'late') { '1' } else { '0' }
        $env:TOWN_IDLE_SHARED = if ($tag -eq 'first') { '1' } else { '0' }
        $env:TOWN_IDLE_VIEW = ''
        $env:TOWN_IDLE_OUT = "$v/$stage/$tag"
        godot --headless --audio-driver Dummy --fixed-fps 60 -- --e2e=_town_idle_audit
    }
    $env:TOWN_IDLE_SHARED = '0'
    $env:TOWN_IDLE_OUT = "$v/$stage/frames"
    foreach ($group in 'Resident3,Resident1,Resident2,Resident4','Resident5,Resident6,dallae,gapdol','eoksoe') {
        $env:TOWN_IDLE_LATE = if ($group -eq 'eoksoe') { '1' } else { '0' }
        $env:TOWN_IDLE_VIEW = $group
        godot --windowed --resolution 1280x720 --disable-vsync --audio-driver Dummy --fixed-fps 60 -- --e2e=_town_idle_audit
    }
}
$env:TOWN_IDLE_SOURCE = $env:TOWN_IDLE_LATE = $env:TOWN_IDLE_VIEW = $env:TOWN_IDLE_SHARED = $env:TOWN_IDLE_OUT = $null
python "$v/tools/compare.py"
python "$v/tools/proof.py" all
```

첫 방문 12명과 합류 뒤 12명에 안주인·선비·첫 장면 장정의 몸을 별도로 얹어 총 27건을 비교했다. 보정 대상 19건이 기준을 만족하고 다른 대기를 쓰는 8건은 전후 수치가 같다. 한 차례 단독 촬영이 끝난 뒤 잔존 리소스 4개가 보고됐다. 같은 장면의 상세 로그 재실행에서 해당 오류는 없었다. [자료관 검사](catalog-check.json)는 [기존 결과](catalog-before.json)와 일치한다. 기존 불일치 92건은 그대로다.

## 원격 반영 기록

게임 [38015853a](https://github.com/genesiskoo/joseon-hunters/commit/38015853a312ad4fece23aaf050146586d638386)의 검수 문서에 적힌 `b799937f`는 이 자료의 로컬 제작 커밋이다. 원격에는 `9c570010`을 기준으로 #1575 주민 대기 보정과 플레이 변화 기록만 분리해 반영했다. 원본 영상과 실측값은 그대로다.

[자료관 대조 기록](catalog-manifest.json)의 두 해시는 Git에 저장된 LF 기준이다. 자료관 482개 항목 중 주민 관련 자료 7개의 연결 8건과 실행 시 사용하는 배역 정보 13건을 갱신했다. 로컬 보관 자료를 포함한 기존 불일치 92건은 전후 동일하다. Git 추적 자료로만 대조하면 과거 참조 파일 124개가 없어 전후 각각 248건이 나온다. 두 조건 모두 이번 보정으로 늘어난 불일치는 없다.
