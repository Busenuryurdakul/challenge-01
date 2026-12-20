# ZIP paketini O1 karta kopyalar ve açar. Kart sonucu üretmez.
param(
    [string]$KartIp = "192.168.7.2",
    [string]$Kullanici = "gemstone",
    [string]$Anahtar = "$env:USERPROFILE\.ssh\gemstone_o1",
    [string]$Zip = ""
)

$ErrorActionPreference = "Stop"
if (-not $Zip) {
    $adaylar = @(
        (Join-Path (Split-Path $PSScriptRoot -Parent) "o1-aktarim.zip"),
        (Join-Path $PSScriptRoot "o1-aktarim.zip"),
        (Join-Path $PSScriptRoot "..\o1-aktarim.zip")
    )
    $Zip = $adaylar | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $Zip) {
        throw "o1-aktarim.zip bulunamadı"
    }
}
$Zip = (Resolve-Path $Zip).Path
$hedef = "{0}@{1}" -f $Kullanici, $KartIp
$ssh = @("-o", "StrictHostKeyChecking=accept-new")
if (Test-Path $Anahtar) {
    $ssh = @("-i", $Anahtar) + $ssh
}

Write-Host "Kart: $hedef"
Write-Host "ZIP: $Zip"
scp @ssh $Zip "${hedef}:/home/gemstone/o1-aktarim.zip"
ssh @ssh $hedef "rm -rf /home/gemstone/o1-aktarim && mkdir -p /home/gemstone/o1-aktarim && python3 -m zipfile -e /home/gemstone/o1-aktarim.zip /home/gemstone && chmod +x /home/gemstone/o1-aktarim/*.sh && ls -la /home/gemstone/o1-aktarim"
Write-Host "Aktarım tamam. Kart testini henüz başlatmayın; önce bağlantı ve ortam kaydı alın."
