# -*- coding: utf-8 -*-
"""
盲文识别系统主应用 - 使用Qwen3-VL模型识别盲文
"""

import os
import uuid
import base64
import json
import requests
import cv2
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename

from config import (
    UPLOAD_FOLDER, TEMP_FOLDER,
    ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH
)
from recognition.braille_map import text_to_braille, braille_to_text


# Qwen3-VL API配置
API_BASE_URL = "https://api.modelverse.cn/v1"
API_KEY = "6DoPRrb82omjp8IuA1930eDb-196B-46A5-839D-D6FdDd12"
MODEL_NAME = "Qwen/Qwen3-VL-235B-A22B-Instruct"

# API请求头
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# 确保路径正确
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_FOLDER = os.path.join(BASE_DIR, 'templates')
STATIC_FOLDER = os.path.join(BASE_DIR, 'static')

app = Flask(__name__,
            template_folder=TEMPLATE_FOLDER,
            static_folder=STATIC_FOLDER)

# 配置
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['TEMP_FOLDER'] = TEMP_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 确保目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TEMP_FOLDER, exist_ok=True)


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def image_to_base64(image_path):
    """将图片转换为base64编码"""
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')


def recognize_with_qwen(image_path):
    """使用Qwen3-VL模型识别盲文"""
    # 将图片编码为base64
    base64_image = image_to_base64(image_path)

    # 构建请求 - 使用更精确的提示词
    prompt = """这是一张盲文图片。盲文由凸起的点组成，通常每行有多个盲文符号。

请仔细识别并输出图片中所有的盲文对应的文字。直接输出文字，不要有任何解释或前缀。如果图片中没有盲文，请输出"未检测到盲文"。"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 1000,
        "temperature": 0.1
    }

    # 发送请求
    response = requests.post(
        f"{API_BASE_URL}/chat/completions",
        headers=HEADERS,
        json=payload,
        timeout=120
    )

    if response.status_code != 200:
        raise Exception(f"API请求失败: {response.status_code}")

    result = response.json()
    content = result['choices'][0]['message']['content']

    return content


def parse_recognition_result(result_text):
    """解析模型返回的识别结果"""
    text = result_text.strip()
    confidence = 0.8  # 默认高置信度

    # 清理常见的前缀
    prefixes = ['识别结果:', '盲文内容:', '文字:', '识别到:', 'Output:']
    for prefix in prefixes:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()

    # 如果模型说没有检测到盲文
    no_braille_phrases = ['没有盲文', '未检测到', '无盲文', 'no braille', 'not braille']
    for phrase in no_braille_phrases:
        if phrase in text:
            confidence = 0.0
            break

    return {
        "text": text,
        "confidence": confidence,
        "language": "未知",
        "raw_result": result_text
    }


def create_visualization(image_path, recognized_text):
    """创建可视化图片"""
    img = cv2.imread(image_path)
    if img is None:
        return None

    height, width = img.shape[:2]

    # 创建标注图片
    vis_img = img.copy()

    # 添加背景
    overlay = vis_img.copy()
    cv2.rectangle(overlay, (0, 0), (width, 60), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, vis_img, 0.3, 0, vis_img)

    # 添加识别结果文字
    cv2.putText(vis_img, f"识别结果: {recognized_text[:30]}...",
                (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # 添加边框
    cv2.rectangle(vis_img, (5, 5), (width - 5, height - 5), (0, 255, 0), 2)

    return vis_img


def recognize_braille(filepath):
    """识别盲文的主函数"""
    # 使用Qwen3-VL识别
    raw_result = recognize_with_qwen(filepath)

    # 解析结果
    parsed = parse_recognition_result(raw_result)

    # 创建可视化
    visualization = create_visualization(filepath, parsed['text'])

    return {
        'text': parsed['text'],
        'confidence': parsed['confidence'],
        'patterns_count': len(parsed['text']) if parsed['text'] else 0,
        'visualization': visualization,
        'details': [{
            'pattern': 'VL模型识别',
            'char': parsed['text'],
            'confidence': parsed['confidence']
        }],
        'raw_result': parsed['raw_result']
    }


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """处理图片上传和识别"""
    if 'file' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400

    if file and allowed_file(file.filename):
        # 保存上传的文件
        filename = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
        file.save(filepath)

        try:
            # 识别盲文
            result = recognize_braille(filepath)

            # 生成可视化图片
            vis_filepath = os.path.join(
                app.config['TEMP_FOLDER'],
                f"vis_{unique_name}"
            )
            if result['visualization'] is not None:
                cv2.imwrite(vis_filepath, result['visualization'])

            # 返回结果
            return jsonify({
                'success': True,
                'text': result['text'],
                'confidence': result['confidence'],
                'patterns_count': result['patterns_count'],
                'original_image': f"/uploads/{unique_name}",
                'visualization_image': f"/temp/{os.path.basename(vis_filepath)}" if result['visualization'] is not None else None,
                'details': result['details'],
                'raw_result': result.get('raw_result', '')
            })

        except Exception as e:
            import traceback
            error_msg = f"识别失败: {str(e)}"
            print(f"[错误] {error_msg}")
            print(traceback.format_exc())
            return jsonify({'error': error_msg}), 500

    return jsonify({'error': '不支持的文件格式'}), 400


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """提供上传文件访问"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/temp/<filename>')
def temp_file(filename):
    """提供临时文件访问"""
    return send_from_directory(app.config['TEMP_FOLDER'], filename)


@app.route('/api/recognize', methods=['POST'])
def api_recognize():
    """API接口：纯JSON响应"""
    if 'image' not in request.files:
        return jsonify({'error': '没有提供图片'}), 400

    file = request.files['image']

    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400

    if file and allowed_file(file.filename):
        # 保存临时文件
        filename = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(TEMP_FOLDER, unique_name)
        file.save(filepath)

        try:
            # 识别
            result = recognize_braille(filepath)

            # 清理临时文件
            os.remove(filepath)

            return jsonify({
                'success': True,
                'text': result['text'],
                'confidence': result['confidence'],
                'patterns_count': result['patterns_count'],
                'raw_result': result.get('raw_result', '')
            })

        except Exception as e:
            import traceback
            error_msg = f"识别失败: {str(e)}"
            print(f"[错误] {error_msg}")
            print(traceback.format_exc())
            return jsonify({'error': error_msg}), 500

    return jsonify({'error': '不支持的文件格式'}), 400


@app.route('/convert', methods=['POST'])
def convert_text():
    """文本与盲文互转"""
    data = request.json

    if 'text' not in data:
        return jsonify({'error': '没有提供文本'}), 400

    text = data['text']
    mode = data.get('mode', 'to_braille')

    if mode == 'to_braille':
        result = text_to_braille(text)
    elif mode == 'to_text':
        result = braille_to_text(text)
    else:
        return jsonify({'error': '无效的转换模式'}), 400

    return jsonify({
        'success': True,
        'result': result,
        'mode': mode
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
