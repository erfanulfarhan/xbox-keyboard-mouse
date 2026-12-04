# Builds dist\KBM-Pad.zip (KBM-Pad.exe + kbm-pad.ini + guide). Used by GitHub Actions; works locally too.
# Needs Python 3.13 on PATH.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

python -m pip install --quiet --disable-pip-version-check pyinstaller==6.22.3
python -I tests\test_logic.py

# ViGEmClient.dll (MIT, Nefarius) comes from the vgamepad 0.2.0 source package; the hash is pinned.
$dll = 'build\ViGEmClient.dll'
New-Item -ItemType Directory -Force build | Out-Null
if (-not (Test-Path $dll)) {
  # Plain download: "pip download" would run vgamepad's setup, which launches the ViGEmBus installer.
  New-Item -ItemType Directory -Force build\src | Out-Null
  $sdist = (Invoke-RestMethod https://pypi.org/pypi/vgamepad/0.2.0/json).urls |
    Where-Object packagetype -eq 'sdist' | Select-Object -First 1
  Invoke-WebRequest $sdist.url -OutFile build\src\vgamepad-0.2.0.tar.gz
  tar -xzf build\src\vgamepad-0.2.0.tar.gz -C build\src
  Copy-Item build\src\vgamepad-0.2.0\vgamepad\win\vigem\client\x64\ViGEmClient.dll $dll
}
$want = '2bf0cb1d809039573c922737d298a1653d4dbc61408060ff45a9bcfde82e97d2'
$got = (Get-FileHash $dll -Algorithm SHA256).Hash.ToLower()
if ($got -ne $want) { throw "ViGEmClient.dll hash mismatch: $got" }

$ErrorActionPreference = 'Continue'  # PyInstaller logs to stderr
python -m PyInstaller --noconfirm --clean --onefile --console --name KBM-Pad --add-binary "$dll;." kbm_pad.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
$ErrorActionPreference = 'Stop'

$pkg = 'dist\KBM-Pad'
New-Item -ItemType Directory -Force $pkg | Out-Null
Copy-Item dist\KBM-Pad.exe, docs\README.txt, LICENSE, THIRD-PARTY-NOTICES.txt $pkg
python -I -c "import sys; sys.path.insert(0, '.'); import kbm_pad; open(r'$pkg\kbm-pad.ini', 'w', encoding='utf-8').write(kbm_pad.DEFAULT_INI)"
Compress-Archive -Path $pkg -DestinationPath dist\KBM-Pad.zip -Force
Get-FileHash dist\KBM-Pad.zip -Algorithm SHA256 | ForEach-Object { "KBM-Pad.zip sha256 $($_.Hash.ToLower())" }
