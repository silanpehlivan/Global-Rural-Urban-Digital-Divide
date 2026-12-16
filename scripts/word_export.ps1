# Word export of the filled report template: updates the table of contents and every field (PAGEREF in the
# program-outcome table), saves the final .docx and a .pdf, and logs the page count of the main text
# (from bookmark b1 = "1. Giriş" to bookmark b9e = last paragraph of Bölüm 9; the template allows 10-15 pages).
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\word_export.ps1 -Src <in.docx> -DocxOut <out.docx> -PdfOut <out.pdf> -Log <log.txt>
#
# Open a copy of the built file, never the file Word may already have open.
param(
  [string]$Src,
  [string]$DocxOut,
  [string]$PdfOut,
  [string]$Log
)
function Write-Stage([string]$m) {
  $line = (Get-Date -Format 'HH:mm:ss') + ' ' + $m
  Add-Content -Path $Log -Value $line -Encoding UTF8
}
Set-Content -Path $Log -Value ((Get-Date -Format 'HH:mm:ss') + ' basla') -Encoding UTF8
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Src, $false, $false)
  Write-Stage 'acildi'
  $doc.Repaginate()
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  $doc.Fields.Update() | Out-Null
  $doc.Repaginate()
  foreach ($t in $doc.TablesOfContents) { $t.UpdatePageNumbers() }
  $doc.Fields.Update() | Out-Null
  Write-Stage 'icindekiler ve alanlar guncellendi'
  $first = $doc.Bookmarks.Item('b1').Range.Information(3)
  $last = $doc.Bookmarks.Item('b9e').Range.Information(3)
  $refs = $doc.Bookmarks.Item('bk').Range.Information(3)
  Write-Stage ('ana metin: fiziksel sayfa ' + $first + '-' + $last + ' = ' + ($last - $first + 1) + ' sayfa; Kaynaklar s.' + $refs + '; toplam ' + $doc.ComputeStatistics(2))
  foreach ($name in @('b3', 'b4', 'b5', 'b6', 'b6e', 'b7', 'b8', 'bekd', 'bozet', 'bson')) {
    Write-Stage ('yer imi ' + $name + ': sayfa (bolum numarasiyla) ' + $doc.Bookmarks.Item($name).Range.Information(1))
  }
  $doc.SaveAs2($DocxOut, 16)
  Write-Stage 'docx kaydedildi'
  $doc.ExportAsFixedFormat($PdfOut, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
  Write-Stage 'pdf aktarildi'
  $doc.Close($false)
} catch {
  Write-Stage ('HATA: ' + $_.Exception.Message)
} finally {
  $word.Quit()
  Write-Stage 'bitti'
}
