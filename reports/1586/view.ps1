$ErrorActionPreference='Stop'
$dir=$PSScriptRoot
$u=[Text.UTF8Encoding]::new($false)
$names=[ordered]@{p237="도호 발앞의 돌";g4="제단 앞 네 기둥";p158="묘실 입구";s2="참도 교차로";p165="안쪽 묘실";p162="비석과 곁방";g1="북서쪽 돌";g2="남서쪽 돌";g3="남동쪽 돌";g5="귀새 발앞의 돌";p274="다른 시드의 북동쪽 돌";p236="보스 방 밖의 계단";p238="외곽 통로";p159="서쪽 곁방";p160="동쪽 곁방";p161="서쪽 묘실";p163="끝방과 계단";p164="지하 계단";p166="서쪽 곁방";p259="동쪽 묘실";p260="끝방의 벽";s1="입구의 문양";s3="입구의 석등";s4="참도 중간"}
$index=@{}
$config=Get-Content "$dir/positions.json" -Encoding utf8 -Raw|ConvertFrom-Json
foreach($plan in $config.psobject.Properties){
  $key=$plan.Name.Split('_')
  $area=if($key[0] -eq 'bongmil'){'구미원'}else{"현궁 $($key[-2])층"}
  foreach($entry in $plan.Value){
    $id=[string]$entry[1]
    $index[$id]=[ordered]@{id=$id;title="$area  ·  "+$names[$id];cls=if($entry[2] -eq 'gwisae'){"귀새"}else{"도호"};seed=[int]$key[-1];pos=$entry[0];pond=($area -eq '구미원');control=($id -in 'p236','p238')}
  }
}
$lines=[IO.File]::ReadAllLines("$dir/viewer.html")
$data=@($names.Keys|ForEach-Object {$index[$_]})
if($data.Count -ne 24 -or $index.Count -ne $data.Count){throw "목록 확인"}
foreach($row in $data){foreach($phase in 'before','after'){if(!(Test-Path "$dir/$phase/$($row.id).jpg")){throw "사진 확인"}}}
$shots=@(Select-String -Path "$dir/before.log" -Pattern '^SHOT ' -Encoding utf8|ForEach-Object {$_.Line})
$shots2=@(Select-String -Path "$dir/after.log" -Pattern '^SHOT ' -Encoding utf8|ForEach-Object {$_.Line})
if($shots.Count -ne 24 -or (Compare-Object $shots $shots2)){throw '카메라 좌표 불일치'}
$payload=ConvertTo-Json -InputObject $data -Depth 5 -Compress
[IO.File]::WriteAllText("$dir/index.html",($lines -join "`n").Replace('/*DATA*/',$payload),$u)
[IO.File]::WriteAllText("$dir/records.json",$payload,$u)
[IO.File]::WriteAllLines("$dir/cameras.txt",[string[]]$shots,$u)
"사진 24쌍, 좌표 24쌍 일치"
