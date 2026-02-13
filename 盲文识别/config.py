# -*- coding: utf-8 -*-
"""
双拼盲文识别配置文件
"""

import os

# 基础路径配置（动态获取当前文件所在目录）
def get_base_dir():
    return os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else os.getcwd()

BASE_DIR = get_base_dir()
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
TEMP_FOLDER = os.path.join(BASE_DIR, 'static', 'temp')
SAMPLES_FOLDER = os.path.join(BASE_DIR, 'data', 'braille_samples')

# 确保目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TEMP_FOLDER, exist_ok=True)
os.makedirs(SAMPLES_FOLDER, exist_ok=True)

# 上传配置
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大16MB

# 盲文配置
BRAILLE_DOT_COUNT = 6          # 盲文点数
BRAILLE_COLS = 2                # 盲文列数
BRAILLE_ROWS = 3                # 盲文行数

# 图像处理配置
TARGET_DPI = 300               # 目标DPI
MIN_DOT_SIZE = 5               # 最小点大小（像素）
MAX_DOT_SIZE = 50              # 最大点大小（像素）
BINARY_THRESHOLD = 127          # 二值化阈值

# 识别配置
CONFIDENCE_THRESHOLD = 0.7      # 置信度阈值
