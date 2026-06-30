# Keyboard Mapper - Clipboard Tool (Windows)
# Reads clipboard, converts, copies result back

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Mapper = Join-Path $ScriptDir "keyboard_mapper_win.py"
$Config = Join-Path $ScriptDir "kbm_config.py"

Add-Type -AssemblyName System.Windows.Forms

try {
    $text = [System.Windows.Forms.Clipboard]::GetText()
} catch {
    exit 1
}

if (-not $text) {
    exit 1
}

# read optional layout config
$args = ""
$A = python "$Config" get layout_a 2>$null
$B = python "$Config" get layout_b 2>$null
if ($A) { $args = "$args --from $A" }
if ($B) { $args = "$args --to $B" }

$result = python "$Mapper" $args $text 2>$null

if (-not $result) {
    exit 1
}

try {
    [System.Windows.Forms.Clipboard]::SetText($result)
} catch {
    Write-Host $result
}
