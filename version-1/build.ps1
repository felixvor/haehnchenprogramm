<#
Builds the full Haehnchenprogramm package: React frontend -> dist\static,
Flask backend -> dist\server.exe (via PyInstaller).

Usage:  powershell -ExecutionPolicy Bypass -File build.ps1

Existing databases in dist\database are never touched.
#>

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

Write-Host "==> Installing/checking npm dependencies..."
npm install

Write-Host "==> Building React frontend (npm run build)..."
npm run build

if (-not (Test-Path "$root\build\index.html")) {
    throw "React build failed: '$root\build\index.html' not found."
}

Write-Host "==> Building server.exe with PyInstaller..."
# --workpath keeps PyInstaller's intermediate files out of .\build, which is
# also the React output folder we copy into dist\static below.
python -m PyInstaller server.spec --noconfirm --workpath "$root\.pyinstaller-build"

if (-not (Test-Path "$root\dist\server.exe")) {
    throw "PyInstaller build failed: '$root\dist\server.exe' not found."
}

Write-Host "==> Assembling dist\static..."
$distStatic = "$root\dist\static"
if (Test-Path $distStatic) {
    Remove-Item $distStatic -Recurse -Force
}
Copy-Item "$root\build" $distStatic -Recurse
# CRA's build output has its own nested "static" subfolder (build\static\css, build\static\js).
# Flask serves dist\static directly as the static root, so that nested folder must be flattened
# up (dist\static\css, not dist\static\static\css) or every asset 404s at runtime.
Get-ChildItem "$distStatic\static" | Move-Item -Destination $distStatic -Force
Remove-Item "$distStatic\static" -Recurse -Force

if (-not (Test-Path "$distStatic\js\*.js") -or -not (Test-Path "$distStatic\css\*.css")) {
    throw "dist\static sieht falsch aus (js/css fehlen direkt unter dist\static) - Flask würde 404s liefern."
}

Write-Host "==> Ensuring dist\database exists..."
$distDatabase = "$root\dist\database"
if (-not (Test-Path $distDatabase)) {
    New-Item -ItemType Directory -Path $distDatabase | Out-Null
    Write-Host "    created empty dist\database"
} else {
    Write-Host "    dist\database already exists, left untouched"
}

Write-Host "==> Done. Start dist\server.exe to run the program."
