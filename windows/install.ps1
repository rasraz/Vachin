# Keyboard Mapper - Windows Installer

$InstallDir = "$env:LOCALAPPDATA\kbm-clip"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ConfigTool = Join-Path (Split-Path $ScriptDir -Parent) "kbm_config.py"

Write-Host "Installing keyboard-mapper to: $InstallDir"

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
}

Copy-Item (Join-Path $ScriptDir "keyboard_mapper_win.py") (Join-Path $InstallDir "keyboard_mapper_win.py") -Force
Copy-Item (Join-Path $ScriptDir "kbm-clip.ps1") (Join-Path $InstallDir "kbm-clip.ps1") -Force
Copy-Item $ConfigTool (Join-Path $InstallDir "kbm_config.py") -Force

$batchContent = "@echo off`npython `"$InstallDir\keyboard_mapper_win.py`" %*"
Set-Content -Path "$InstallDir\kbm-clip.cmd" -Value $batchContent

$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($userPath -notlike "*$InstallDir*") {
    [Environment]::SetEnvironmentVariable("PATH", "$userPath;$InstallDir", "User")
    $env:PATH = "$env:PATH;$InstallDir"
    Write-Host "Added to PATH"
}

# set shortcut via config tool
try {
    python "$InstallDir\kbm_config.py" shortcut on
} catch {
    Write-Host "Could not set shortcut automatically."
    Write-Host "  Right-click kbm-clip.lnk on Desktop -> Properties -> Shortcut key"
}

Write-Host ""
Write-Host "Done."
Write-Host ""
Write-Host "Manage config: python $InstallDir\kbm_config.py help"
Write-Host ""
Write-Host "To uninstall:"
Write-Host "  Remove-Item -Recurse -Force '$InstallDir'"
Write-Host "  Remove-Item '$env:USERPROFILE\Desktop\kbm-clip.lnk'"
