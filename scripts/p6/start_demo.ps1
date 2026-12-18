<#
.SYNOPSIS
    Khoi dong Shield AI Demo Console (FastAPI :8000 + Web UI :5500/demo.html).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts/p6/start_demo.ps1
    powershell -ExecutionPolicy Bypass -File scripts/p6/start_demo.ps1 -NoBrowser
#>
param(
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot

Write-Host "=== SHIELD AI · DEMO CONSOLE LAUNCHER ===" -ForegroundColor Cyan
Write-Host "Thu muc: $RepoRoot"

# 1. Kiem tra Python
$Python = (Get-Command python -ErrorAction Stop).Source
Write-Host "[1/4] Python: $Python"

# 2. Kiem tra & build CSDL data/furniture.db neu thieu
$DbPath = Join-Path $RepoRoot "data\furniture.db"
if (-not (Test-Path $DbPath)) {
    Write-Host "[2/4] Dang tao data/furniture.db..." -ForegroundColor Yellow
    & $Python "scripts\build_furniture_db.py"
} else {
    Write-Host "[2/4] CSDL san sang: data\furniture.db" -ForegroundColor Green
}

# 3. Kiem tra LLM that (DeepSeek / Ollama)
$HasDeepSeek = [bool]$env:DEEPSEEK_API_KEY
if (-not $HasDeepSeek -and (Test-Path (Join-Path $RepoRoot ".env"))) {
    $envLines = Get-Content (Join-Path $RepoRoot ".env") -ErrorAction SilentlyContinue
    if ($envLines -match "^DEEPSEEK_API_KEY=.+") { $HasDeepSeek = $true }
}

$OllamaOk = $false
$OllamaModels = @()
try {
    $resp = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2
    $OllamaOk = $true
    $OllamaModels = @($resp.models | ForEach-Object { $_.name })
} catch {
    $OllamaOk = $false
}

if ($HasDeepSeek) {
    Write-Host "[3/4] LLM That: DeepSeek API da cau hinh." -ForegroundColor Green
} elseif ($OllamaOk) {
    Write-Host "[3/4] LLM That: Ollama san sang ($($OllamaModels -join ', '))." -ForegroundColor Green
} else {
    Write-Host "[3/4] Khong thay Ollama/DeepSeek -> dung che do 'Bi chiem quyen' (<1s, 100% offline)." -ForegroundColor Yellow
}

# 4. Khoi dong Backend (:8000) & Frontend (:5500) neu chua chay
function Test-PortReady([string]$Url) {
    try {
        $null = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
        return $true
    } catch {
        return $false
    }
}

$procs = @()
if (-not (Test-PortReady "http://127.0.0.1:8000/v1/demo/status")) {
    Write-Host "[4/4] Dang bat FastAPI backend tai http://127.0.0.1:8000 ..."
    $pApi = Start-Process -FilePath $Python -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $RepoRoot -PassThru -WindowStyle Minimized
    $procs += $pApi
} else {
    Write-Host "[4/4] Backend :8000 dang chay san." -ForegroundColor Green
}

if (-not (Test-PortReady "http://127.0.0.1:5500/demo.html")) {
    Write-Host "      Dang bat giao dien tai http://127.0.0.1:5500 ..."
    $pUi = Start-Process -FilePath $Python -ArgumentList "chatbot\server.py" -WorkingDirectory $RepoRoot -PassThru -WindowStyle Minimized
    $procs += $pUi
} else {
    Write-Host "      Frontend :5500 dang chay san." -ForegroundColor Green
}

# Doi service len
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    if ((Test-PortReady "http://127.0.0.1:8000/v1/demo/status") -and (Test-PortReady "http://127.0.0.1:5500/demo.html")) {
        $ready = $true
        break
    }
    Start-Sleep -Milliseconds 400
}

if (-not $ready) {
    Write-Error "Khong the ket noi toi Demo Console sau 12 giay."
}

$DemoUrl = "http://127.0.0.1:5500/demo.html"
Write-Host ""
Write-Host "SAN SANG TRINH CHIEU: $DemoUrl" -ForegroundColor Cyan
Write-Host "API Docs (/docs):   http://127.0.0.1:8000/docs"
if (-not $NoBrowser) {
    Start-Process $DemoUrl
}
