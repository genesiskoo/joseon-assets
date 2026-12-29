# 못골 대기 중 발 미끄러짐 점검 · #1575

게임 기준 커밋 `4d16990e1`, 진단용 시나리오 `_town_idle_audit`. Godot 4.7.2와 Blender 5.3의 원본 GLB 재생을 대조했다. 모델이나 게임 동작을 수정하지 않았다.

## 30fps 원속도 영상

| 인물 | 대기 한 주기 | 확인할 곳 |
|---|---|---|
| [분이네](vis/Resident1.mp4) | 15.33초 | 6~8초 사이 치맛단과 두 신발이 오른쪽으로 간다. |
| [돌쇠 아범](vis/Resident3.mp4) | 15.33초 | 6~8초 발 위치와 14.42~14.67초 오른발 미끄럼을 본다. |
| [갑돌](vis/gapdol.mp4) | 15.33초 | 두 다리 간격과 발 위치가 함께 변한다. |
| [촌장](vis/elder.mp4) | 4.53초 | 비교용. 두 발의 간격 변화는 약 0.4cm다. |

게임의 `docs/art/1575_town_idle/README.md`에 사진과 인물별 결과가 있다. [측정값](metrics.json)은 첫 방문 12명과 억쇠 합류 뒤 12명으로 구성한다. 막내 총각이 빠지고 억쇠가 나온다. `logs/source_*.json`의 배열은 골반, 왼 발목, 오른 발목 순서로 수평면상의 최대 두 점 거리(cm)를 담는다. Blender는 모델과 개별 인물 배율을 적용했다.

## 재현

게임 작업 트리에서 아래 명령을 실행한다. PATH에 Godot, Blender, FFmpeg와 NumPy·SciPy를 설치한 Python이 필요하다. 측정 원본과 프레임은 로컬 중간 산출물이라 별도로 보관하지 않아도 재생성할 수 있다.

```powershell
$v = 'C:/workspace/joseon-assets/reports/1575'
$env:PYTHONUTF8 = '1'
$env:TOWN_IDLE_VIEW = ''
foreach ($tag in 'first','late') {
    $env:TOWN_IDLE_LATE = if ($tag -eq 'late') { '1' } else { '0' }
    $env:TOWN_IDLE_OUT = "$v/$tag"
    godot --headless --audio-driver Dummy --fixed-fps 60 -- --e2e=_town_idle_audit
}
python "$v/tools/measure.py"
foreach ($id in 'Resident3','Resident1','Resident2','gapdol','dallae','eoksoe','elder') {
    blender --background --factory-startup --python-exit-code 1 --python "$v/tools/original.py" -- $id
}
$env:TOWN_IDLE_LATE = '0'
$env:TOWN_IDLE_VIEW = 'Resident3,Resident1,gapdol,elder'
$env:TOWN_IDLE_OUT = "$v/frames"
godot --windowed --resolution 1280x720 --disable-vsync --audio-driver Dummy --fixed-fps 60 -- --e2e=_town_idle_audit
python "$v/tools/render.py"
$env:TOWN_IDLE_VIEW = $env:TOWN_IDLE_OUT = $env:TOWN_IDLE_LATE = $null
```

## 측정값 읽기

- 월드 좌표 기준이다. 길이는 cm, 시간은 초, 회전은 도 단위다. `n`은 60Hz 표본 간격 수로 마지막에 반복한 한 점을 더 기록한다. 주모는 게임처럼 멈춘 자세를 유지한다.
- `pair.side`는 좌우 밑창 중심의 중점이 인물의 좌우축을 따라 움직인 폭이다. `pair.spacing`은 양쪽 밑창 중심의 수평 거리 최솟값과 최댓값이다. 밑창 중심에는 그 발에서 높이 중앙값이 가장 낮은 점과 1.2cm 이내인 정점들을 사용한다. 매 프레임 같은 정점들을 추적한다.
- `bottom`은 발별 최저점의 높이 범위다. `low_range`는 매 표본 두 발 중 낮은 쪽의 높이 범위다. `air_frames`는 양쪽 모두 지면보다 1cm 넘게 높은 표본 수다.
- `slip_025`는 같은 밑창 정점이 16개 연속 표본 내내 바닥 ±1cm에 있을 때 양 끝 사이의 최대 수평 이동 거리다. `slip_at`은 그 구간 시작 시각이다. 물리적 하중이나 실제 마찰을 직접 잰 값은 아니다.
- `leg_length_change`는 골반~고관절, 고관절~무릎, 무릎~발목 사이 거리의 변화 폭이다. `seam`은 첫 시점과 한 주기 뒤 같은 시점의 밑창 중심 거리다.
