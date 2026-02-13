@echo off
REM 中文盲文OCR系统 - EXE打包脚本（Windows）

echo ========================================
echo 中文盲文OCR系统 - EXE打包工具
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未检测到Python
    pause
    exit /b 1
)

echo ✓ Python已安装
echo.

REM 检查PyInstaller
pip list | findstr PyInstaller >nul 2>&1
if errorlevel 1 (
    echo 安装PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo 错误: PyInstaller安装失败
        pause
        exit /b 1
    )
)

echo ✓ PyInstaller已安装
echo.

REM 清理旧的构建
echo 清理旧的构建文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "*.spec" del *.spec

echo ✓ 清理完成
echo.

REM 开始打包
echo 开始打包...
echo 这可能需要几分钟，请耐心等待...
echo.

pyinstaller launcher.spec

if errorlevel 1 (
    echo 错误: 打包失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✓ 打包成功！
echo ========================================
echo.
echo EXE文件位置: dist\中文盲文OCR系统\中文盲文OCR系统.exe
echo.
echo 下一步:
echo 1. 进入 dist\中文盲文OCR系统 目录
echo 2. 双击 中文盲文OCR系统.exe 运行
echo.
pause
