# Instala tudo numa máquina Windows zerada. Rode no PowerShell, dentro da pasta da skill:  powershell -ExecutionPolicy Bypass -File instalar.ps1
$ErrorActionPreference = 'Stop'
function Tem($c) { $null -ne (Get-Command $c -ErrorAction SilentlyContinue) }
if (-not (Tem python)) { winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements }
if (-not (Tem ffmpeg)) { winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements }
if (-not (Test-Path "C:\Program Files\Google\Chrome\Application\chrome.exe")) { winget install -e --id Google.Chrome --accept-source-agreements --accept-package-agreements }
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
[Environment]::SetEnvironmentVariable('CHROME', 'C:\Program Files\Google\Chrome\Application\chrome.exe', 'User')
python scripts\verificar.py
