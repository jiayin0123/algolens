# 同时启动后端与前端（开发模式）
#
# 用法：powershell -ExecutionPolicy Bypass -File scripts\dev.ps1
#
# 注意：PATH 上的 `python` 是 MSYS2 版（没有 pip），必须用 backend 里的 venv。

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root 'backend\.venv\Scripts\python.exe'
$frontend = Join-Path $root 'frontend'

if (-not (Test-Path $python)) {
    Write-Host "找不到虚拟环境：$python" -ForegroundColor Red
    Write-Host "先执行：D:\python\python.exe -m venv backend\.venv"
    Write-Host "然后：  backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt"
    exit 1
}

Write-Host "启动后端 http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process -FilePath $python -ArgumentList '-m', 'app' -WorkingDirectory (Join-Path $root 'backend')

Start-Sleep -Seconds 2

Write-Host "启动前端 http://localhost:5173 ..." -ForegroundColor Cyan
Push-Location $frontend
try {
    pnpm dev
} finally {
    Pop-Location
}
