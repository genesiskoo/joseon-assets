# 개발일지 소재 촬영 (보드 #1500) — #1376 짙은 안개 전/후. 작업 트리 한 곳 · 무대 하나를 세로 Movie Maker로 찍는다.
# 쓰는 법: .\shoot.ps1 -Side before|after -Stage grass|cave|day [-Zoom 1.0] [-Tag t1]
# 본진 e2e 단독 잠금(.git\joseon-e2e.gate.lock → joseon-e2e.lock)을 쥐고 돈다 — 남의 시간 민감 시험을 안 흔들게.
param(
    [Parameter(Mandatory)][ValidateSet('before', 'after')][string]$Side,
    [Parameter(Mandatory)][string]$Stage,
    [string]$Zoom = '1.0',
    [string]$Tag = 'take',
    [string]$Pos = '-1080,-185',     # 세로 모니터(1080x1920) 왼쪽 위
    [int]$WaitLockSec = 900
)
$ErrorActionPreference = 'Stop'
$main = 'C:\workspace\joseon'
$site = Join-Path $main ".claude\worktrees\1500-fog-$Side"
$outDir = 'C:\workspace\joseon-sns\drafts\2026-12-11_devlog_fog1376_motion\raw'
New-Item -ItemType Directory -Force $outDir | Out-Null
$base = Join-Path $outDir ("{0}_{1}_{2}" -f $Side, $Stage, $Tag)
$avi = "$base.avi"; $log = "$base.log"
Remove-Item $avi, $log -ErrorAction SilentlyContinue

function Open-Lock([string]$path) {
    $until = (Get-Date).AddSeconds($WaitLockSec)
    while ($true) {
        try { return [IO.File]::Open($path, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::Read) }
        catch { if ((Get-Date) -gt $until) { throw "잠금 대기 초과: $path" }; Start-Sleep -Seconds 3 }
    }
}
$gate = $null; $big = $null
try {
    $gate = Open-Lock (Join-Path $main '.git\joseon-e2e.gate.lock')
    $big = Open-Lock (Join-Path $main '.git\joseon-e2e.lock')
    $env:JOSEON_AUDIT_STAGE = $Stage
    $env:JOSEON_AUDIT_ZOOM = $Zoom
    $a = @('--path', $site, '--write-movie', $avi, '--fixed-fps', '60', '--resolution', '1080x1920', '--position', $Pos,
        '--log-file', $log, '--', '--e2e=_devlog_fog_shoot')
    $exe = 'C:\Program Files (x86)\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe'
    $p = Start-Process $exe -ArgumentList $a -PassThru -Wait -WindowStyle Normal
    "godot exit=$($p.ExitCode)"
}
finally {
    foreach ($h in @($big, $gate)) { if ($h) { $h.SetLength(0); $h.Close() } }
    Remove-Item Env:JOSEON_AUDIT_STAGE, Env:JOSEON_AUDIT_ZOOM -ErrorAction SilentlyContinue
}
if (Test-Path $log) { Select-String -Path $log -Pattern '^MARK|FAIL|SCRIPT ERROR|ERROR:' -Encoding UTF8 | Select-Object -First 20 | ForEach-Object { $_.Line } }
if (Test-Path $avi) { "{0}  {1:N0} MB  {2}" -f (Split-Path $avi -Leaf), ((Get-Item $avi).Length / 1MB), ((ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0 $avi) -join ' ') }
else { "영상 없음: $avi" }
