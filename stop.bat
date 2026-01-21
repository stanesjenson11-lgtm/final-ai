@echo off
REM Stop the AI Agent Platform

echo Stopping AI Agent Platform...
docker compose -f docker/docker-compose.gpu.yml down
echo.
echo Platform stopped
pause
