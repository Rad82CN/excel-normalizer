# Build a standalone Windows executable with PyInstaller.
# Run from the project root:  powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

python -m PyInstaller --noconfirm --clean packaging/excel-normalizer.spec

Write-Host ""
Write-Host "Build complete: $projectRoot\dist\excel-normalizer\"
Write-Host "Run it with:    dist\excel-normalizer\excel-normalizer.exe"
