# Start Frontend with Full Paths
# This works even if Node.js is not in PATH

Write-Host "Finding Node.js installation..." -ForegroundColor Yellow

# Common Node.js installation paths
$nodePaths = @(
    "C:\Program Files\nodejs\node.exe",
    "C:\Program Files (x86)\nodejs\node.exe",
    "$env:LOCALAPPDATA\Programs\nodejs\node.exe",
    "$env:ProgramFiles\nodejs\node.exe"
)

$nodeExe = $null
foreach ($path in $nodePaths) {
    if (Test-Path $path) {
        $nodeExe = $path
        Write-Host "Found Node.js at: $nodeExe" -ForegroundColor Green
        break
    }
}

if (-not $nodeExe) {
    Write-Host "ERROR: Could not find Node.js installation" -ForegroundColor Red
    Write-Host "Please install Node.js from: https://nodejs.org/" -ForegroundColor Yellow
    exit 1
}

# Get the directory
$nodeDir = Split-Path $nodeExe -Parent

# Run vite using full path
Write-Host "Starting Vite dev server..." -ForegroundColor Yellow
Write-Host ""

& $nodeExe "$PSScriptRoot\node_modules\vite\bin\vite.js"
