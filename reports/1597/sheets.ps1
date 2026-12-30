$ErrorActionPreference='Stop'
$d=$PSScriptRoot
Add-Type -AssemblyName System.Drawing
$font=[Drawing.Font]::new("Malgun Gothic",21,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
$sub=[Drawing.Font]::new("Malgun Gothic",18,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
$text=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(240,230,210))
$mint=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(147,212,196))
$gold=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(232,173,110))
$rule=[Drawing.Pen]::new([Drawing.Color]::FromArgb(83,85,81),1)
$enc=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object {$_.MimeType -eq 'image/jpeg'}
function New-ComparisonPage([string]$name,[string[]]$list) {
 $img=[Drawing.Bitmap]::new(1280,864)
 $g=[Drawing.Graphics]::FromImage($img)
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 $g.Clear([Drawing.Color]::FromArgb(24,29,33))
 for($i=0;$i -lt 4;$i++) {
  $a=$list[$i].Split('|')
  $p=[Drawing.Image]::FromFile("$d/img/"+$a[0]+".jpg")
  $x=640*($i%2)
  $y=432*[int]([math]::Floor($i/2))
  $g.DrawImage($p,[Drawing.Rectangle]::new($x,($y+52),640,380),[Drawing.Rectangle]::new([int]$a[1],[int]$a[2],640,380),[Drawing.GraphicsUnit]::Pixel)
  $g.DrawString($a[3],$font,$text,($x+19),($y+11))
  $size=$g.MeasureString($a[4],$sub)
  $accent=if($i -lt 2){$mint}else{$gold}
  $g.DrawString($a[4],$sub,$accent,[single]($x+619-$size.Width),[single]($y+13))
  $p.Dispose()
 }
 $g.DrawLine($rule,639,0,639,863)
 foreach($q in 94,90,86,82) {
  $par=[Drawing.Imaging.EncoderParameters]::new(1)
  $par.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]$q)
  $img.Save("$d/$name.jpg",$enc,$par)
  $par.Dispose()
  if((Get-Item "$d/$name.jpg").Length -lt 295000){break}
 }
 $img.Dispose()
 $g.Dispose()
 Get-Item "$d/$name.jpg"|Select-Object Name, Length
}
New-ComparisonPage 'dungeons' @(
'gwana_ok_2_1_beom_apjabi|161|58|빈 관아 옥 2층|범의 앞잡이와 창귀 둘',
'gotjip_gul_3_1_beom_apjabi|188|39|곳집 굴 3층|범의 앞잡이와 창귀 둘',
'hyeongung_2_1_soemeogi_elder|152|91|현궁 2층|석등 옆 쇠먹이 맏이',
'sollbaram_amja_3_1_soemeogi_elder|183|75|솔바람 암자 터 3단|봉인 방의 쇠먹이 맏이')
New-ComparisonPage 'story' @(
'kkotmudeom_0_1_hwajeok|201|66|꽃무덤 들|꽃밭의 화적',
'kkotmudeom_0_1_t05_heossi|151|64|꽃무덤 들 · 설화 재현|허 씨와 연못의 콩쥐',
'gaeulgeoji_deul_0_1_t01_satto|157|86|가을걷이 들 · 설화 재현|사또 어른과 하인 둘',
'galbat_naru_0_1_t13_seonju|143|62|갈밭나루 · 설화 재현|선주의 망령과 제물의 넋')
New-ComparisonPage 'origin' @(
'soeburi_1_10_gwangbu_neok|170|61|쇠부리 폐광 1층|광부 넋',
'beomgul_2_1_beom_apjabi|166|59|범굴 2층|창귀 무리를 이끄는 범의 앞잡이',
'soeburi_2_1_soemeogi_elder|193|72|쇠부리 폐광 2층|불가살이의 첫 새끼, 쇠먹이 맏이',
'soeburi_3_1_boss_bulgasari|184|81|쇠부리 폐광 3층|불가살이')
New-ComparisonPage 'prison' @(
'gwana_ok_1_1_hwajeok|181|53|빈 관아 옥 1층|옥졸 자리에 선 화적',
'gwana_ok_1_23_changgwi|152|65|빈 관아 옥 1층|뜰의 창귀',
'gwana_ok_2_1_changgwi_b|456|61|빈 관아 옥 2층|광부 넋과 같은 몸의 창귀',
'gwana_ok_2_1_vampire_bat|191|66|빈 관아 옥 2층|감방 안 흡혈 박쥐')
New-ComparisonPage 'bandits' @(
'kkotmudeom_0_1_hwajeok|201|66|꽃무덤 들|꽃 핀 사람 자리',
'gwana_ok_1_1_hwajeok|181|53|빈 관아 옥 1층|옥졸 자리',
'beomgul_1_1_hwajeok|151|59|범굴 1층|산적굴로 읽히는 화적 무리',
'uldaesup_0_1_hwajeok|169|61|울대숲|대숲 안의 화적')
$font.Dispose();$sub.Dispose();$text.Dispose();$mint.Dispose();$gold.Dispose();$rule.Dispose()
