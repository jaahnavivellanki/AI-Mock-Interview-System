@echo off
REM Quick setup script for Windows

echo 🚀 AI Interview Simulator - Quick Start
echo ========================================

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  .env file not found!
    echo Creating .env from .env.example...
    copy .env.example .env
    echo ✅ .env created. Please update with your OpenAI API key.
) else (
    echo ✅ .env file exists
)

REM Check Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker not found. Please install Docker Desktop.
    exit /b 1
)

echo ✅ Docker found

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose not found. Please install Docker Compose.
    exit /b 1
)

echo ✅ Docker Compose found
echo.
echo 🐳 Starting services with Docker Compose...
docker-compose up --build
