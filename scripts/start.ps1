# AlgoLens 一键启动
#
# 用法：右键「使用 PowerShell 运行」，或
#       powershell -ExecutionPolicy Bypass -File scripts\start.ps1
#
# 这个脚本只做三件事：检查 venv、检查前端产物、启动服务。
# 不自动装依赖——装依赖需要联网，评审机器上静默失败比明确报错更糟。

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root 'backend\.venv\Scripts\python.exe'
$dist = Join-Path $root 'frontend\dist\index.html'

function Fail($message, $fix) {
    Write-Host ""
    Write-Host "  $message" -ForegroundColor Red
    if ($fix) {
        Write-Host ""
        Write-Host "  修复方式：" -ForegroundColor Yellow
        Write-Host "    $fix"
    }
    Write-Host ""
    exit 1
}

Write-Host ""
Write-Host "  AlgoLens" -ForegroundColor Cyan
Write-Host "  交互式算法学习与可视化平台" -ForegroundColor DarkGray
Write-Host ""

if (-not (Test-Path $python)) {
    Fail "找不到 Python 虚拟环境：$python" `
        "D:\python\python.exe -m venv backend\.venv; backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt"
}

if (-not (Test-Path $dist)) {
    Write-Host "  前端还没构建，只提供 API。" -ForegroundColor Yellow
    Write-Host "  要看到完整页面，先执行：cd frontend; pnpm install; pnpm build" -ForegroundColor DarkGray
    Write-Host ""
}

Write-Host "  启动中……" -ForegroundColor DarkGray

Push-Location (Join-Path $root 'backend')
try {
    & $python -m app
} finally {
    Pop-Location
}