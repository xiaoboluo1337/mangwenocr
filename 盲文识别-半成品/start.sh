#!/bin/bash

# 中文盲文OCR系统 - Linux/Mac启动脚本

echo "========================================"
echo "中文盲文OCR识别系统 - 启动脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未检测到Python3，请先安装Python 3.8+"
    exit 1
fi

echo "✓ Python已安装"
echo ""

# 检查依赖
echo "检查依赖..."
python3 -m pip list | grep Flask > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "安装依赖中..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "错误: 依赖安装失败"
        exit 1
    fi
fi

echo "✓ 依赖已安装"
echo ""

# 创建必要的目录
mkdir -p data/models
mkdir -p data/history
mkdir -p data/results
mkdir -p logs

echo "✓ 目录已创建"
echo ""

# 启动Flask服务器
echo "启动Flask服务器..."
echo "服务器地址: http://localhost:5000"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

python3 app.py
