# Karttaki O1 sonuclarini yeni bir klasore alir. Eski yedegin uzerine yazmaz.
param(
    [string]$KartIp = "213.250.137.177",
    [int]$Port = 2222,
    [string]$Kullanici = "busenuryurdakul",
    [string]$Anahtar = "$env:USERPROFILE\.ssh\gemstone_o1",
    [string]$Hedef = ""
)

$ErrorActionPreference = "Stop"
$takim = Split-Path $PSScriptRoot -Parent
if (-not $Hedef) {
    $Hedef = Join-Path $takim ("o1-sonuclar\cekilen-" + (Get-Date -Format "yyyy-MM-dd-HHmm"))
}
if (Test-Path $Hedef) {
    throw "Hedef zaten var, uzerine yazilmaz: $Hedef"
}
New-Item -ItemType Directory -Force -Path $Hedef | Out-Null
$uzak = "{0}@{1}" -f $Kullanici, $KartIp
$ssh = @("-P", "$Port", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
$sshKomut = @("-p", "$Port", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
if (Test-Path $Anahtar) {
    $ssh = @("-i", $Anahtar) + $ssh
    $sshKomut = @("-i", $Anahtar) + $sshKomut
}

ssh @sshKomut $uzak "test -d `$HOME/o1-aktarim/sonuclar"
scp @ssh -r "${uzak}:o1-aktarim/sonuclar/." $Hedef
Write-Host "Sonuclar: $Hedef"
Get-ChildItem $Hedef -Recurse -File | Select-Object FullName, Length
