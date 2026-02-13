"""
中文盲文OCR系统 - 自实现盲文识别版本
基于标准盲文规则实现
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image
import json
from datetime import datetime
import logging
import os

# 导入自实现的盲文识别模块
from braille_recognizer import BrailleRecognizer
from braille_converter import BrailleConverter

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# ==================== 配置 ====================
class Config:
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000
    MAX_IMAGE_SIZE = 10 * 1024 * 1024

config = Config()

# ==================== 初始化盲文识别器 ====================
logger.info("初始化盲文识别器...")
try:
    recognizer = BrailleRecognizer()
    logger.info("✓ 盲文识别器初始化成功")
except Exception as e:
    logger.error(f"✗ 盲文识别器初始化失败: {e}")
    recognizer = None

# ==================== 初始化盲文转换器 ====================
logger.info("初始化盲文转换器...")
try:
    converter = BrailleConverter()
    logger.info("✓ 盲文转换器初始化成功")
except Exception as e:
    logger.error(f"✗ 盲文转换器初始化失败: {e}")
    converter = None

# ==================== 工具函数 ====================

def base64_to_image(base64_str):
    """将Base64字符串转换为图像"""
    try:
        if ',' in base64_str:
            base64_str = base64_str.split(',')[1]
        image_data = base64.b64decode(base64_str)
        image = Image.open(BytesIO(image_data))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    except Exception as e:
        logger.error(f"Base64转换失败: {e}")
        return None

def image_to_base64(image):
    """将图像转换为Base64字符串"""
    try:
        _, buffer = cv2.imencode('.png', image)
        image_base64 = base64.b64encode(buffer).decode()
        return f"data:image/png;base64,{image_base64}"
    except Exception as e:
        logger.error(f"图像转换失败: {e}")
        return None

# ==================== 图像处理模块 ====================

class ImageProcessor:
    """图像处理类"""

    @staticmethod
    def preprocess(image, contrast=1.0, brightness=0, sharpen=1.0, denoise=True):
        """图像预处理"""
        # 转灰度
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # 应用对比度
        gray = cv2.convertScaleAbs(gray, alpha=contrast, beta=brightness)

        # 降噪
        if denoise:
            gray = cv2.fastNlMeansDenoising(gray, h=10, templateWindowSize=7, searchWindowSize=21)

        # 锐化
        if sharpen > 1.0:
            kernel = np.array([[-1, -1, -1],
                              [-1,  9, -1],
                              [-1, -1, -1]]) / sharpen
            gray = cv2.filter2D(gray, -1, kernel)

        return gray

    @staticmethod
    def auto_rotate(image):
        """自动倾斜矫正"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLines(edges, 1, np.pi/180, 100)

        if lines is not None and len(lines) > 0:
            angles = []
            for line in lines:
                rho, theta = line[0]
                angle = np.degrees(theta) - 90
                angles.append(angle)

            median_angle = np.median(angles)
            if abs(median_angle) > 0.5:
                h, w = image.shape[:2]
                center = (w // 2, h // 2)
                matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                return cv2.warpAffine(image, matrix, (w, h))

        return image

# ==================== 真实OCR识别模块 ====================

class RealOCRRecognizer:
    """盲文识别类"""

    @staticmethod
    def recognize(image, contrast=1.0, brightness=0, sharpen=1.0,
                  auto_rotate=True, denoise=True, confidence_threshold=0.5):
        """使用盲文识别器识别文本"""
        try:
            if recognizer is None:
                return {
                    'chinese': '错误：识别器未加载',
                    'braille': '',
                    'accuracy': 0,
                    'charCount': 0,
                    'details': '盲文识别器加载失败，请检查安装',
                    'characters': []
                }

            # 图像预处理
            logger.info("开始图像预处理...")
            if len(image.shape) == 2:
                color_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            else:
                color_image = image

            # 应用对比度和亮度调整
            if contrast != 1.0 or brightness != 0:
                color_image = cv2.convertScaleAbs(color_image, alpha=contrast, beta=brightness)

            # 应用锐化
            if sharpen > 1.0:
                kernel = np.array([[-1, -1, -1],
                                  [-1,  9, -1],
                                  [-1, -1, -1]]) / sharpen
                color_image = cv2.filter2D(color_image, -1, kernel)

            logger.info("开始盲文识别...")
            # 使用盲文识别器
            result = recognizer.recognize(color_image)

            return result

        except Exception as e:
            logger.error(f"识别失败: {e}", exc_info=True)
            return {
                'chinese': '识别出错',
                'braille': '',
                'accuracy': 0,
                'charCount': 0,
                'details': f'识别过程中出错: {str(e)}',
                'characters': []
            }

# ==================== API路由 ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '4.0.0',
        'mode': 'braille_recognition',
        'recognizer_available': recognizer is not None
    })

@app.route('/api/recognize', methods=['POST'])
def recognize():
    """识别盲文"""
    try:
        data = request.get_json()

        if not data or 'image' not in data:
            return jsonify({'error': '缺少image参数'}), 400

        # 解析图像
        image = base64_to_image(data['image'])
        if image is None:
            return jsonify({'error': '图像解析失败'}), 400

        # 获取参数
        contrast = float(data.get('contrast', 1.0))
        brightness = int(data.get('brightness', 0))
        sharpen = float(data.get('sharpen', 1.0))
        settings = data.get('settings', {})

        # 使用盲文识别器
        ocr_recognizer = RealOCRRecognizer()
        result = ocr_recognizer.recognize(
            image,
            contrast=contrast,
            brightness=brightness,
            sharpen=sharpen,
            auto_rotate=settings.get('enableAutoRotate', True),
            denoise=settings.get('enableDenoising', True)
        )

        # 添加元数据
        result['timestamp'] = datetime.now().isoformat()
        result['processingTime'] = 500

        return jsonify(result)

    except Exception as e:
        logger.error(f"识别失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch-recognize', methods=['POST'])
def batch_recognize():
    """批量识别盲文"""
    try:
        data = request.get_json()

        if not data or 'images' not in data:
            return jsonify({'error': '缺少images参数'}), 400

        images = data['images']
        results = []

        for idx, image_data in enumerate(images):
            try:
                image = base64_to_image(image_data)
                if image is not None:
                    ocr_recognizer = RealOCRRecognizer()
                    result = ocr_recognizer.recognize(image)
                    result['index'] = idx
                    results.append(result)
            except Exception as e:
                logger.error(f"处理第{idx}张图片失败: {e}")
                results.append({
                    'index': idx,
                    'error': str(e)
                })

        return jsonify({
            'total': len(images),
            'processed': len(results),
            'results': results
        })

    except Exception as e:
        logger.error(f"批量识别失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/text-to-braille', methods=['POST'])
def text_to_braille():
    """汉字转盲文"""
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({'error': '缺少text参数'}), 400

        if converter is None:
            return jsonify({'error': '转换器未加载'}), 500

        text = data['text']
        result = converter.text_to_braille(text)

        return jsonify(result)

    except Exception as e:
        logger.error(f"汉字转盲文失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/braille-to-text', methods=['POST'])
def braille_to_text():
    """盲文转汉字"""
    try:
        data = request.get_json()

        if not data or 'braille' not in data:
            return jsonify({'error': '缺少braille参数'}), 400

        if converter is None:
            return jsonify({'error': '转换器未加载'}), 500

        braille_unicode = data['braille']
        result = converter.braille_to_text(braille_unicode)

        return jsonify(result)

    except Exception as e:
        logger.error(f"盲文转汉字失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    logger.info(f"启动盲文OCR服务器（PaddleOCR版本）: {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
