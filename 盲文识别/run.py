# -*- coding: utf-8 -*-
"""
运行脚本 - 快速启动盲文识别系统
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

if __name__ == '__main__':
    print("=" * 50)
    print("双拼盲文识别系统")
    print("=" * 50)
    print("\n正在启动服务器...")
    print("请在浏览器中打开: http://localhost:5000")
    print("\n按 Ctrl+C 停止服务器")
    print("-" * 50)

    # 启动Flask应用
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=True
    )
