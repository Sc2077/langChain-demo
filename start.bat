@echo off
echo Starting SQL QA System...
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found!
    echo Please create virtual environment first.
    pause
    exit /b 1
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 启动 FastAPI 服务器
echo Starting FastAPI server on http://localhost:8000
echo.
echo Open your browser and visit:
echo   - Login page: http://localhost:8000/login
echo   - API docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server.
echo.

uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload