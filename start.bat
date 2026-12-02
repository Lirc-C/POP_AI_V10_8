@echo off
cd /d "%~dp0"
if not exist .env copy /Y .env.example .env >nul
docker info >nul 2>&1
if errorlevel 1 (echo Docker Desktop is not running. & pause & exit /b 1)
docker compose up -d --build
if errorlevel 1 (docker compose ps & pause & exit /b 1)
echo.
echo POP AI V10.1 started.
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo Health: http://localhost:8000/api/health
echo Neo4j: http://localhost:7474
pause
