$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$dir=$PSScriptRoot
$target=Join-Path $PWD "docs/art/1594_neunggol_guard"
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
Export-ShotPairs "mounds" @(
 @("graves","비 내리는 봉분 사이",188,0,856,526),
 @("cross","비가 갠 뒤  ·  갈림길 동쪽",248,0,771,472))
Export-ShotPairs "elite" @(
 @("cart","정예 능지기  ·  수레길",277,2,721,439),
 @("elites","정예 궁녀의 넋  ·  바위 아래",243,0,737,430))
Export-ShotPairs "road" @(
 @("road","동쪽 길  ·  기본 시야",0,0,1280,720),
 @("curve","같은 자리  ·  빗속 확대",238,0,851,548))
$font.Dispose();$label.Dispose();$prev.Dispose();$post.Dispose()