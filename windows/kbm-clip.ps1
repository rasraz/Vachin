# Keyboard Mapper - Clipboard Tool (Windows)
# Reads selected/copied text, converts it, copies to clipboard

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Mapper = Join-Path $ScriptDir "keyboard_mapper_win.py"

Add-Type -AssemblyName System.Windows.Forms

try {
    $text = [System.Windows.Forms.Clipboard]::GetText()
} catch {
    Write-Host "No text selected/copied"
    exit 1
}

if (-not $text) {
    Write-Host "No text selected/copied"
    exit 1
}

$result = python "$Mapper" $text 2>$null

if (-not $result) {
    exit 1
}

try {
    [System.Windows.Forms.Clipboard]::SetText($result)
} catch {
    Write-Host $result
}
