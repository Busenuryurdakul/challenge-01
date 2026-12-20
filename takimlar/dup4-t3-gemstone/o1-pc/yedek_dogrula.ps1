# Windows yedegini manifest ile dogrular. Kart gerekmez. Dosya yazmaz.
param(
    [string]$Arsiv = ""
)

$ErrorActionPreference = "Stop"
$kok = Split-Path $PSScriptRoot -Parent
if (-not $Arsiv) {
    $aday = Get-ChildItem (Join-Path $PSScriptRoot "arsiv") -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        Select-Object -First 1
    if (-not $aday) { throw "o1-pc\arsiv altinda yedek yok" }
    $Arsiv = $aday.FullName
}
$manifestYol = Join-Path $Arsiv "manifest.json"
$zipYol = Join-Path $Arsiv "o1-sonuclar.zip"
if (-not (Test-Path $manifestYol)) { throw "manifest.json yok: $manifestYol" }
if (-not (Test-Path $zipYol)) { throw "o1-sonuclar.zip yok: $zipYol" }

$manifest = Get-Content $manifestYol -Raw -Encoding UTF8 | ConvertFrom-Json
$zipHash = (Get-FileHash $zipYol -Algorithm SHA256).Hash.ToLowerInvariant()
if ($zipHash -ne $manifest.zip_sha256) {
    throw "ZIP hash uyusmuyor"
}

$kaynak = Join-Path $kok "o1-sonuclar"
$eksik = @()
$uyusmaz = @()
foreach ($kayit in $manifest.dosyalar) {
    $yol = Join-Path $kaynak ($kayit.yol -replace "/", "\")
    if (-not (Test-Path $yol)) {
        $eksik += $kayit.yol
        continue
    }
    $hash = (Get-FileHash $yol -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $kayit.sha256) {
        $uyusmaz += $kayit.yol
    }
}

$ikinci = Join-Path $env:USERPROFILE ("Documents\dup4-o1-yedek\" + (Split-Path $Arsiv -Leaf) + "\o1-sonuclar.zip")
$ikinciVar = Test-Path $ikinci
$ikinciHashOk = $false
if ($ikinciVar) {
    $ikinciHashOk = ((Get-FileHash $ikinci -Algorithm SHA256).Hash.ToLowerInvariant() -eq $manifest.zip_sha256)
}

Write-Host "Arsiv: $Arsiv"
Write-Host "Dosya: $($manifest.dosya_sayisi)"
Write-Host "ZIP SHA256: $zipHash"
Write-Host "Eksik: $($eksik.Count)"
Write-Host "Uyusmaz: $($uyusmaz.Count)"
Write-Host "Ikinci kopya: $ikinciVar hash_ok=$ikinciHashOk"
if ($eksik.Count -or $uyusmaz.Count -or -not $ikinciHashOk) {
    if ($eksik.Count) { $eksik | ForEach-Object { Write-Host "EKSIK $_" } }
    if ($uyusmaz.Count) { $uyusmaz | ForEach-Object { Write-Host "UYUSMAZ $_" } }
    throw "Yedek dogrulamasi basarisiz"
}
Write-Host "Yedek dogrulandi. Kart olmadan da sonuclara ulasilabilir."
