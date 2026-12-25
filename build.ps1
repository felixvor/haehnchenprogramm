# Baut das Programm und legt es in den Ordner "version-2" neben "entwicklung", sonst nach "Programm".
# Aufruf: powershell -ExecutionPolicy Bypass -File build.ps1
# Vorhandene Daten im Zielordner werden nie angefasst.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$ziel = [IO.Path]::GetFullPath("$PSScriptRoot\..\..\version-2")
if (-not (Test-Path "$ziel\daten")) { $ziel = "$PSScriptRoot\Programm" }
function Assert-Ok($was) { if ($LASTEXITCODE -ne 0) { throw "$was ist fehlgeschlagen." } }

if (-not (Test-Path ".venv")) { python -m venv .venv; Assert-Ok "venv" }
$py = "$PSScriptRoot\.venv\Scripts\python.exe"
& $py -m pip install -q --disable-pip-version-check -r requirements-dev.txt; Assert-Ok "pip"
Push-Location ui
npm ci --no-audit --no-fund; Assert-Ok "npm"
npm run build; Assert-Ok "Oberflaeche"
Pop-Location
& $py -X utf8 -m pytest -q -n 4; Assert-Ok "Tests"
& $py -m PyInstaller haehnchenprogramm.spec --noconfirm --distpath $ziel --workpath .bau; Assert-Ok "PyInstaller"
Write-Host "Fertig. Das Programm liegt in: $ziel"
