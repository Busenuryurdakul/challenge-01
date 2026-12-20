# Karttaki O1 sonuçlarını bilgisayara geri alır.
param(
    [string]$KartIp = "192.168.7.2",
    [string]$Kullanici = "gemstone",
    [string]$Anahtar = "$env:USERPROFILE\.ssh\gemstone_o1",
    [string]$Hedef = ""
)

$ErrorActionPreference = "Stop"
if (-not $Hedef) {
    $Hedef = Join-Path (Get-Location) "o1-sonuclar"
}
New-Item -ItemType Directory -Force -Path $Hedef | Out-Null
$uzak = "{0}@{1}" -f $Kullanici, $KartIp
$ssh = @("-o", "StrictHostKeyChecking=accept-new")
if (Test-Path $Anahtar) {
    $ssh = @("-i", $Anahtar) + $ssh
}

scp @ssh -r "${uzak}:/home/gemstone/o1-aktarim/sonuclar/." $Hedef
Write-Host "Sonuçlar: $Hedef"
Get-ChildItem $Hedef -Recurse | Select-Object FullName, Length, LastWriteTime
