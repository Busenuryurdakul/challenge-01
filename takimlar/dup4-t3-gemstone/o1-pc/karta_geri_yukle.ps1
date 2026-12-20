# Windows yedegini yeni O1 oturumunda karta geri koyar. Kart sonucunu silmez; ayri klasore acar.
param(
    [string]$KartIp = "213.250.137.177",
    [int]$Port = 2222,
    [string]$Kullanici = "busenuryurdakul",
    [string]$Anahtar = "$env:USERPROFILE\.ssh\gemstone_o1",
    [string]$Arsiv = ""
)

$ErrorActionPreference = "Stop"
if (-not $Arsiv) {
    $aday = Get-ChildItem (Join-Path $PSScriptRoot "arsiv") -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        Select-Object -First 1
    if (-not $aday) { throw "o1-pc\arsiv altinda yedek yok" }
    $Arsiv = $aday.FullName
}
$zipYol = Join-Path $Arsiv "o1-sonuclar.zip"
$manifestYol = Join-Path $Arsiv "manifest.json"
if (-not (Test-Path $zipYol)) { throw "ZIP yok: $zipYol" }
$manifest = Get-Content $manifestYol -Raw -Encoding UTF8 | ConvertFrom-Json
$zipHash = (Get-FileHash $zipYol -Algorithm SHA256).Hash.ToLowerInvariant()
if ($zipHash -ne $manifest.zip_sha256) { throw "ZIP hash uyusmuyor" }

$uzak = "{0}@{1}" -f $Kullanici, $KartIp
$ssh = @("-P", "$Port", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
$sshKomut = @("-p", "$Port", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
if (Test-Path $Anahtar) {
    $ssh = @("-i", $Anahtar) + $ssh
    $sshKomut = @("-i", $Anahtar) + $sshKomut
}

scp @ssh $zipYol "${uzak}:o1-sonuclar-windows.zip"
scp @ssh $manifestYol "${uzak}:o1-sonuclar-windows-manifest.json"
ssh @sshKomut $uzak "python3 -m zipfile -e `$HOME/o1-sonuclar-windows.zip `$HOME && ls -la `$HOME/o1-sonuclar | head"
Write-Host "Kartta acilan kopya: ~/o1-sonuclar"
Write-Host "Bu islem yeni olcum uretmez."
