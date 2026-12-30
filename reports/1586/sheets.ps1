$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$dir=$PSScriptRoot
$target=Join-Path $PWD "docs/art/1586_tomb_walls"
[void][IO.Directory]::CreateDirectory($target)
$encoder=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object MimeType -eq 'image/jpeg'
$font=[Drawing.Font]::new("Malgun Gothic",19,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
$label=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(223,212,191))
$prev=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(183,184,181))
$post=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(160,220,203))
function Export-ShotPairs([string]$name,[array]$pairs) {
 $height=0; foreach($r in $pairs){$height+=48+[Math]::Round([double]$r[5]*640/$r[4])}
 $sheet=[Drawing.Bitmap]::new(1280,[int]$height)
 $g=[Drawing.Graphics]::FromImage($sheet)
 $g.Clear([Drawing.Color]::FromArgb(23,27,34))
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $y=0
 foreach($r in $pairs){
  $id,$text,$sx,$sy,$sw,$sh=$r
  $h=[int][Math]::Round([double]$sh*640/$sw)
  foreach($i in 0,1){
   $prefix=@("before","after")[$i]
   $shot=[Drawing.Image]::FromFile("$dir/$prefix/$id.jpg")
   $x=640*$i
   $g.DrawString(@("개선 전","개선 후")[$i],$font,@($prev,$post)[$i],$x+15,$y+10)
   $g.DrawString($text,$font,$label,$x+114,$y+10)
   $g.DrawImage($shot,[Drawing.Rectangle]::new($x,($y+48),640,$h),[int]$sx,[int]$sy,[int]$sw,[int]$sh,[Drawing.GraphicsUnit]::Pixel)
   $shot.Dispose()
  }
  $y+=48+$h
 }
 $g.Dispose()
 $dest="$target/$name.jpg"
 foreach ($quality in @(95,92,89,85)){
  $ep=[Drawing.Imaging.EncoderParameters]::new(1)
  $ep.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]$quality)
  $sheet.Save($dest,$encoder,$ep); $ep.Dispose()
  if((Get-Item $dest).Length -le 300000){break}
 }
 $sheet.Dispose()
 (Get-Item $dest)|Select-Object Name,Length
}
Export-ShotPairs "pond" @(
 @("p237","구미원  ·  도호 발앞의 돌",208,40,640,420),
 @("g4","구미원  ·  제단 앞 네 기둥",223,62,842,550))
Export-ShotPairs "tomb" @(
 @("p158","현궁 1층  ·  묘실 입구",183,0,800,485),
 @("p165","현궁 2층  ·  안쪽 묘실",202,0,835,574))
Export-ShotPairs "passage" @(
 @("s2","현궁 1층  ·  참도 교차로",257,42,728,426),
 @("p162","현궁 1층  ·  비석과 곁방",330,100,640,400))
$font.Dispose();$label.Dispose();$prev.Dispose();$post.Dispose()
