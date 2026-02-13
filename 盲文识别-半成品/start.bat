@echo off
REM 中文盲文OCR系统 - Windows启动脚本

echo ========================================
echo 中文盲文OCR识别系统 - 启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo ✓ Python已安装
echo.

REM 检查依赖
echo 检查依赖...
pip list | findstr Flask >nul 2>&1
if errorlevel 1 (
    echo 安装依赖中...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
)

echo ✓ 依赖已安装
echo.

REM 创建必要的目录
if not exist "data" mkdir data
if not exist "data\models" mkdir data\models
if not exist "data\history" mkdir data\history
if not exist "data\results" mkdir data\results
if not exist "logs" mkdir logs

echo ✓ 目录已创建
echo.

REM 启动Flask服务器
echo 启动Flask服务器...
echo 服务器地址: http://localhost:5000
echo.
echo 按 Ctrl+C 停止服务器
echo.

python app.py

pause
