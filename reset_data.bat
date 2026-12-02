@echo off
cd /d "%~dp0"
set /p CONFIRM=Type DELETE to reset Neo4j/MySQL volumes: 
if /I not "%CONFIRM%"=="DELETE" exit /b 1
docker compose down -v
docker compose up -d --build
pause
