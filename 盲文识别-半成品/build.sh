#!/bin/bash

# 中文盲文OCR系统 - EXE打包脚本（Linux/Mac）

echo "========================================"
echo "中文盲文OCR系统 - EXE打包工具"
echo "========================================"
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未检测到Python3"
    exit 1
fi

echo "✓ Python已安装"
echo ""

# 检查PyInstaller
python3 -m pip list | grep PyInstaller > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "安装PyInstaller..."
    pip3 install pyinstaller
    if [ $? -ne 0 ]; then
        echo "错误: PyInstaller安装失败"
        exit 1
    fi
fi

echo "✓ PyInstaller已安装"
echo ""

# 清理旧的构建
echo "清理旧的构建文件..."
rm -rf build dist *.spec

echo "✓ 清理完成"
echo ""

# 开始打包
echo "开始打包..."
echo "这可能需要几分钟，请耐心等待..."
echo ""

pyinstaller launcher.spec

if [ $? -ne 0 ]; then
    echo "错误: 打包失败"
    exit 1
fi

echo ""
echo "========================================"
echo "✓ 打包成功！"
echo "========================================"
echo ""
echo "应用程序位置: dist/中文盲文OCR系统/中文盲文OCR系统"
echo ""
echo "下一步:"
echo "1. 进入 dist/中文盲文OCR系统 目录"
echo "2. 运行: ./中文盲文OCR系统"
echo ""
