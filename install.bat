@echo off
REM 7963 Platform Installation Script for Windows

echo.
echo ========================================
echo 7963 Platform Installation
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is required
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Node.js is required
    pause
    exit /b 1
)

REM Check Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Docker is required
    pause
    exit /b 1
)

echo [OK] All dependencies found
echo.

REM Create environment files
echo Creating environment files...

(
echo # Backend Configuration
echo DEBUG=False
echo HOST=0.0.0.0
echo PORT=8000
echo.
echo # Database
echo DATABASE_URL=postgresql+asyncpg://7963_user:7963_password_secure@postgres:5432/7963_db
echo.
echo # Redis
echo REDIS_URL=redis://:7963_redis_password@redis:6379/0
echo.
echo # Elasticsearch
echo ELASTICSEARCH_HOST=elasticsearch
echo ELASTICSEARCH_PORT=9200
echo.
echo # JWT
echo SECRET_KEY=your-secret-key-change-in-production
echo ALGORITHM=HS256
echo ACCESS_TOKEN_EXPIRE_MINUTES=30
echo.
echo # Logging
echo LOG_LEVEL=INFO
) > .env.backend

(
echo # Frontend Configuration
echo NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
echo NODE_ENV=development
) > .env.frontend

echo [OK] Environment files created
echo.

REM Install backend dependencies
echo Installing backend dependencies...
cd backend\fastapi
pip install -r requirements.txt
cd ..\..
echo [OK] Backend dependencies installed
echo.

REM Install frontend dependencies
echo Installing frontend dependencies...
cd frontend
call npm install
cd ..
echo [OK] Frontend dependencies installed
echo.

REM Start Docker
echo Starting Docker services...
docker-compose up -d

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Services:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo   - PostgreSQL: localhost:5432
echo   - Redis: localhost:6379
echo.
pause
