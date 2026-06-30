# Vachin - Windows Installer

$InstallDir = "$env:LOCALAPPDATA\vachin"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ConfigTool = Join-Path (Split-Path $ScriptDir -Parent) "vachin_config.py"

Write-Host "Installing Vachin to: $InstallDir"

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
}

Copy-Item (Join-Path $ScriptDir "vachin_core_win.py") (Join-Path $InstallDir "vachin_core_win.py") -Force
Copy-Item (Join-Path $ScriptDir "vachin.ps1") (Join-Path $InstallDir "vachin.ps1") -Force
Copy-Item $ConfigTool (Join-Path $InstallDir "vachin_config.py") -Force

$batchContent = "@echo off`npython `"$InstallDir\vachin_core_win.py`" %*"
Set-Content -Path "$InstallDir\vachin.cmd" -Value $batchContent

$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($userPath -notlike "*$InstallDir*") {
    [Environment]::SetEnvironmentVariable("PATH", "$userPath;$InstallDir", "User")
    $env:PATH = "$env:PATH;$InstallDir"
    Write-Host "Added to PATH"
}

# set shortcut via config tool
try {
    python "$InstallDir\vachin_config.py" shortcut on
} catch {
    Write-Host "Could not set shortcut automatically."
    Write-Host "  Right-click vachin.lnk on Desktop -> Properties -> Shortcut key"
}

Write-Host ""
Write-Host "Done."
Write-Host ""
Write-Host "Manage config: python $InstallDir\vachin_config.py help"
Write-Host ""
Write-Host "To uninstall:"
Write-Host "  Remove-Item -Recurse -Force '$InstallDir'"
Write-Host "  Remove-Item '$env:USERPROFILE\Desktop\vachin.lnk'"
