# Contrôles sans danger : rien n'est modifié sur le PC. À lancer avec Windows PowerShell : .\pixel-duo\verifier.ps1
$ErrorActionPreference = 'Stop'
$ici = $PSScriptRoot
function Verifie([string]$Quoi, [bool]$Bon) { if (-not $Bon) { throw "ÉCHEC : $Quoi" }; Write-Host "ok : $Quoi" }

$Sync = [hashtable]::Synchronized(@{ Log = [Collections.ArrayList]::new() })
$modules = Get-ChildItem "$ici/engine/*.ps1" | Sort-Object { $_.Name -ne 'Common.ps1' }, Name
# Lu en UTF-8, comme le fait le logiciel : Windows PowerShell lirait mal les accents.
. ([scriptblock]::Create((($modules | ForEach-Object { [IO.File]::ReadAllText($_.FullName) }) -join "`n")))
function Write-Log([string]$Message) { }

$script = [IO.File]::ReadAllText("$ici/../cle-usb/installe") -replace "`r", ''
Verifie "Installe.ps1 est identique à cle-usb/installe" (($PixelInstaller -replace "`r", '') -ceq $script)
$pixel = @(Get-Catalog)
Verifie 'seul Pixel OS est proposé' ($pixel.Count -eq 1 -and $pixel[0].Id -eq 'pixel-os')

$essai = Join-Path ([IO.Path]::GetTempPath()) "pixel-duo-$PID"
try {
    New-Item -ItemType Directory "$essai/live", "$essai/boot/grub" -Force | Out-Null
    [IO.File]::WriteAllText("$essai/live/filesystem.squashfs", '')
    [IO.File]::WriteAllText("$essai/live/installe", $script)
    $menu = "menuentry 'Installer' {`n  linux /live/vmlinuz boot=live quiet`n}`nmenuentry 'Essayer' {`n  linux /live/vmlinuz boot=live live-media=/dev/disk/by-label/PIXEL_OS quiet`n}`n"
    [IO.File]::WriteAllText("$essai/boot/grub/grub.cfg", $menu)
    Verifie 'le menu de Pixel OS est reconnu' (Test-BootConfigKnown $pixel[0] $essai)
    Update-BootConfig $pixel[0] $essai
    $une = [IO.File]::ReadAllText("$essai/boot/grub/grub.cfg")
    Verifie 'les deux choix cherchent HOPINSTALL' ([regex]::Matches($une, 'live-media=/dev/disk/by-label/HOPINSTALL').Count -eq 2)
    Update-BootConfig $pixel[0] $essai
    Verifie 'recommencer ne change rien' ($une -ceq [IO.File]::ReadAllText("$essai/boot/grub/grub.cfg"))
    [IO.File]::WriteAllText("$essai/live/installe", 'inconnu')
    $refus = try { Assert-PixelInstaller $pixel[0] $essai; $false } catch { $true }
    Verifie 'un script inconnu est refusé' $refus
} finally { Remove-Item $essai -Recurse -Force -ErrorAction SilentlyContinue }
