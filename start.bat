@echo off
REM AI Agent Platform Startup Script for Windows

echo.
echo ===================================
echo AI Agent Workflow Platform Startup
echo ===================================
echo.

REM Check Docker
echo [1/5] Checking Docker installation...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed or not running
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)
echo ✓ Docker found

REM Check Docker daemon
echo [2/5] Checking Docker daemon...
docker ps >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker daemon is not running
    echo Please start Docker Desktop
    pause
    exit /b 1
)
echo ✓ Docker daemon is running

REM Build images
echo [3/5] Building Docker images (this may take a few minutes)...
docker compose -f docker/docker-compose.gpu.yml build
if errorlevel 1 (
    echo ERROR: Failed to build Docker images
    pause
    exit /b 1
)
echo ✓ Docker images built successfully

REM Start services
echo [4/5] Starting services...
docker compose -f docker/docker-compose.gpu.yml up -d
if errorlevel 1 (
    echo ERROR: Failed to start services
    pause
    exit /b 1
)
echo ✓ Services started

REM Wait for services to be healthy
echo [5/5] Waiting for services to be healthy (this may take 30 seconds)...
timeout /t 10 /nobreak >nul

docker compose -f docker/docker-compose.gpu.yml ps

echo.
echo ===================================
echo Platform startup complete!
echo ===================================
echo.
echo API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo To view logs:
echo   docker compose -f docker/docker-compose.gpu.yml logs -f
echo.
echo To stop the platform:
echo   docker compose -f docker/docker-compose.gpu.yml down
echo.
pause
