# Keyboard Mapper - Windows Installer

$InstallDir = "$env:LOCALAPPDATA\kbm-clip"
$BinDir = "$env:LOCALAPPDATA\Microsoft\WindowsApps"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Installing keyboard-mapper to: $InstallDir"

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
}

Copy-Item (Join-Path $ScriptDir "keyboard_mapper_win.py") (Join-Path $InstallDir "keyboard_mapper_win.py") -Force
Copy-Item (Join-Path $ScriptDir "kbm-clip.ps1") (Join-Path $InstallDir "kbm-clip.ps1") -Force

# Create batch wrapper for kbm-clip
$batchContent = "@echo off`npython `"$InstallDir\keyboard_mapper_win.py`" %*"
Set-Content -Path "$InstallDir\kbm-clip.cmd" -Value $batchContent

# Add to PATH if not already
$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($userPath -notlike "*$InstallDir*") {
    [Environment]::SetEnvironmentVariable("PATH", "$userPath;$InstallDir", "User")
    $env:PATH = "$env:PATH;$InstallDir"
    Write-Host "Added to PATH"
}

Write-Host ""
Write-Host "Done."
Write-Host ""
Write-Host "Usage:"
Write-Host "  kbm-clip ""text""     convert and print"
Write-Host "  kbm-clip.ps1         convert clipboard text in-place"
Write-Host ""
Write-Host "To uninstall:"
Write-Host "  Remove-Item -Recurse -Force '$InstallDir'"
Write-Host "  Then remove '$InstallDir' from User PATH"
