# Keyboard Mapper - Windows Installer

$InstallDir = "$env:LOCALAPPDATA\kbm-clip"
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

# Create Desktop shortcut with Ctrl+Shift+T hotkey
$shortcutPath = "$env:USERPROFILE\Desktop\kbm-clip.lnk"
try {
    $WScript = New-Object -ComObject WScript.Shell
    $Shortcut = $WScript.CreateShortcut($shortcutPath)
    $Shortcut.TargetPath = "python.exe"
    $Shortcut.Arguments = "`"$InstallDir\keyboard_mapper_win.py`""
    $Shortcut.WorkingDirectory = "$InstallDir"
    $Shortcut.Description = "Keyboard Layout Mapper"
    $Shortcut.HotKey = "CTRL+SHIFT+T"
    $Shortcut.Save()
    Write-Host "Desktop shortcut created: Ctrl+Shift+T"
} catch {
    Write-Host "Could not create desktop shortcut (Admin rights may be needed)"
    Write-Host "Manual: right-click shortcut -> Properties -> Shortcut key: Ctrl+Shift+T"
}

Write-Host ""
Write-Host "Done."
Write-Host ""
Write-Host "Usage:"
Write-Host "  kbm-clip ""text""     convert and print"
Write-Host "  Double-click desktop shortcut and press Ctrl+Shift+T"
Write-Host ""
Write-Host "To uninstall:"
Write-Host "  Remove-Item -Recurse -Force '$InstallDir'"
Write-Host "  Remove-Item '$shortcutPath'"
