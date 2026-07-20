# Start backend + frontend (run from project root: .\run.ps1)
$Root = $PSScriptRoot
if (-not $Root) { $Root = Get-Location }

Write-Host "Starting Multimodal RAG Application..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Make sure MongoDB is running on localhost:27017 before using signup/signin." -ForegroundColor Yellow
Write-Host ""

$venvActivate = Join-Path $Root "venv\Scripts\Activate.ps1"
$backendDir = Join-Path $Root "backend"
$frontendDir = Join-Path $Root "frontend"

Write-Host "Starting FastAPI Backend (port 8000)..." -ForegroundColor Green
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$backendDir'; & '$venvActivate'; uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
)

Write-Host "Starting Next.js Frontend (port 3000)..." -ForegroundColor Green
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$frontendDir'; npm run dev"
)

Write-Host ""
Write-Host "Both servers are opening in new windows." -ForegroundColor Yellow
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "To start manually instead:" -ForegroundColor DarkGray
Write-Host "  Backend:  cd backend; ..\venv\Scripts\Activate.ps1; uvicorn main:app --reload" -ForegroundColor DarkGray
Write-Host "  Frontend: cd frontend; npm run dev" -ForegroundColor DarkGray
