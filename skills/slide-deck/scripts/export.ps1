# Make a PDF of a deck with PowerPoint on Windows. Embedded fonts show correctly in the PDF. PowerPoint's own picture export does not draw them.
# powershell -ExecutionPolicy Bypass -File export.ps1 deck.pptx (or a folder of decks)      Without PowerPoint: soffice --headless --convert-to pdf deck.pptx
param([Parameter(Mandatory)][string[]]$Decks)
$ErrorActionPreference = "Stop"
$Decks = Get-ChildItem $Decks -Filter *.pptx | Where-Object Name -notlike "~*" | ForEach-Object FullName
$open = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count   # leave it running if the user already has it open
$app = New-Object -ComObject PowerPoint.Application
try {
  foreach ($d in $Decks) {
    $full = $d
    $file = $app.Presentations.Open($full, -1, 0, 0)
    $pdf = [IO.Path]::ChangeExtension($full, 'pdf')
    $file.SaveCopyAs($pdf, 32)
    $file.Close(); $file = $null
    "Saved $pdf"
  }
} finally {
  if ($file) { $file.Close() }
  if ($open -eq 0) { $app.Quit() }
}
