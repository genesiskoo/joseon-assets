$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$dir=$PSScriptRoot
$target=Join-Path $PWD "docs/art/1589_tomb_guard"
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
Export-ShotPairs "guardians" @(
 @("alcove","현궁 1층  ·  석등 옆의 두 무리",178,3,860,553),
 @("hall","현궁 2층  ·  참도의 궁녀들",332,15,645,397))
Export-ShotPairs "spear" @(
 @("east_close","현궁 1층  ·  동쪽 곁방",332,48,648,358),
 @("guards_close","현궁 2층  ·  정예 무리",329,21,706,424))
Export-ShotPairs "party" @(
 @("group","현궁 1층  ·  기본 시야",0,0,1280,720),
 @("deep_close","현궁 2층  ·  석실 안쪽",175,10,865,606))
$font.Dispose();$label.Dispose();$prev.Dispose();$post.Dispose()