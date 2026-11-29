param(
  [Parameter(Mandatory=$true)][string] $Croquis,
  [Parameter(Mandatory=$true)][string] $Output
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$atlas = [System.Drawing.Bitmap]::new(2048, 2048)
$draw = [System.Drawing.Graphics]::FromImage($atlas)
try {
  $draw.Clear([System.Drawing.Color]::FromArgb(15,17,25))
  $draw.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  for ($index = 0; $index -lt 13; $index++) {
    $source = Join-Path $Croquis ('{0:d2}.jpg' -f ($index+1))
    $image = [System.Drawing.Image]::FromFile((Resolve-Path -LiteralPath $source).Path)
    try {
      $x = ($index % 4) * 512 + 88
      $y = [Math]::Floor($index / 4) * 512 + 16
      $slot = [System.Drawing.Rectangle]::new($x, $y, 336, 480)
      $scale = [Math]::Min(336 / $image.Width, 480 / $image.Height)
      $width = [Math]::Round($image.Width * $scale)
      $height = [Math]::Round($image.Height * $scale)
      $draw.DrawImage($image, [int]($x + (336-$width)/2), [int]($y + (480-$height)/2), [int]$width, [int]$height)
    } finally { $image.Dispose() }
  }
  $font = [System.Drawing.Font]::new('Segoe UI', 37, [System.Drawing.FontStyle]::Bold)
  $small = [System.Drawing.Font]::new('Segoe UI', 24)
  $accent = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(0,240,246))
  try {
    $draw.DrawString('PASSARELA', $font, $accent, 537, 1594)
    $draw.DrawString('XEPA', $font, [System.Drawing.Brushes]::White, 537, 1660)
    $draw.DrawString('CROQUIS DE CIANORTE', $small, [System.Drawing.Brushes]::White, 537, 1762)
    $draw.DrawString('SHIFT PARA SUBIR', $small, $accent, 537, 1836)
  } finally { $font.Dispose(); $small.Dispose(); $accent.Dispose() }
  $atlas.Save($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output), [System.Drawing.Imaging.ImageFormat]::Jpeg)
} finally { $draw.Dispose(); $atlas.Dispose() }
