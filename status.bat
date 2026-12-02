@echo off
cd /d "%~dp0"
docker compose ps
powershell -NoProfile -Command "try { Invoke-RestMethod http://localhost:8000/api/health | ConvertTo-Json -Depth 5 } catch { Write-Host $_ }"
pause
