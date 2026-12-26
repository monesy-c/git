@echo off
chcp 936 >nul
setlocal EnableDelayedExpansion

title 学途智导 - 一键启动

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"
set "VPY=%BACKEND%\.venv\Scripts\python.exe"

echo.
echo ============================================
echo     学途智导 - 一键启动
echo     AI 学业规划与竞赛导航助手
echo ============================================
echo.

REM ---------- 1. 定位 Python 3.10~3.12（3.14 太新，依赖装不上） ----------
set "BASE=py -3.10"
%BASE% -c "import sys" >nul 2>nul
if errorlevel 1 set "BASE=python"

%BASE% -c "import sys; sys.exit(0 if sys.version_info[:2] in ((3,10),(3,11),(3,12)) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [错误] 未找到可用的 Python 3.10 ~ 3.12。
    echo        请安装 Python 3.10 或 3.11，安装时务必勾选 "Add to PATH"。
    echo.
    pause
    exit /b 1
)
echo [1/4] 使用 Python：%BASE%

REM ---------- 2. 准备虚拟环境（首次运行会自动安装依赖） ----------
"%VPY%" -c "import fastapi, uvicorn, sqlalchemy, pydantic, jose, passlib" >nul 2>nul
if errorlevel 1 (
    echo [2/4] 首次运行：正在创建虚拟环境并安装依赖，约需 1~3 分钟，请耐心等待...
    if exist "%BACKEND%\.venv" rmdir /s /q "%BACKEND%\.venv"
    %BASE% -m venv "%BACKEND%\.venv"
    if not exist "%VPY%" (
        echo [错误] 虚拟环境创建失败。
        pause
        exit /b 1
    )
    "%VPY%" -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
    "%VPY%" -m pip install -r "%BACKEND%\requirements-core.txt" -i https://pypi.tuna.tsinghua.edu.cn/simple
    if errorlevel 1 (
        echo.
        echo [错误] 依赖安装失败，请检查网络后重新双击本脚本。
        echo        如仍失败，可换镜像：把脚本里的 tuna 改成 aliyun 再试。
        pause
        exit /b 1
    )
) else (
    echo [2/4] 依赖已就绪，跳过安装。
)

REM ---------- 3. 初始化数据库 ----------
echo [3/4] 初始化数据库...
cd /d "%BACKEND%"
"%VPY%" scripts\init_db.py

REM ---------- 4. 启动后端与前端 ----------
echo [4/4] 正在启动后端(8000)与前端(5173)...
start "backend-8000" cmd /k "%VPY% -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

if exist "%FRONTEND%\node_modules" (
    start "frontend-5173" cmd /k "cd /d %FRONTEND% && call npm run dev"
) else (
    start "frontend-5173" cmd /k "cd /d %FRONTEND% && call npm install && call npm run dev"
)

REM ---------- 等待服务启动后打开浏览器 ----------
echo.
echo 服务启动中，约 10 秒后自动打开浏览器...
timeout /t 10 /nobreak >nul
start http://localhost:5173

echo.
echo ============================================
echo   启动完成！浏览器已打开 http://localhost:5173
echo.
echo   请保持「backend-8000」和「frontend-5173」
echo   两个窗口不要关闭，关掉任一窗口服务就会停止。
echo.
echo   本窗口可以关闭。
echo ============================================
pause
