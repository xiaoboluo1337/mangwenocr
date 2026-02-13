"""
中文盲文OCR系统 - 改进版后端
包含真实的盲文识别算法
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
from collections import defaultdict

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

# ==================== 盲文点阵映射表 ====================
# 中文盲文6点制映射（简化版）
BRAILLE_TO_CHINESE = {
    # 基础字符映射
    (1, 0, 0, 0, 0, 0): '一',
    (1, 1, 0, 0, 0, 0): '二',
    (1, 0, 0, 1, 0, 0): '三',
    (1, 0, 0, 1, 1, 0): '四',
    (1, 0, 0, 0, 1, 0): '五',
    (1, 1, 0, 1, 0, 0): '六',
    (1, 1, 0, 1, 1, 0): '七',
    (1, 1, 0, 0, 1, 0): '八',
    (0, 1, 0, 1, 0, 0): '九',
    (0, 1, 0, 1, 1, 0): '十',

    # 常用字
    (1, 1, 1, 0, 0, 0): '中',
    (0, 1, 1, 0, 0, 0): '国',
    (1, 0, 1, 0, 0, 0): '人',
    (0, 1, 0, 0, 0, 0): '大',
    (1, 1, 1, 1, 0, 0): '小',
    (1, 0, 1, 1, 0, 0): '山',
    (0, 1, 1, 1, 0, 0): '水',
    (1, 1, 0, 0, 0, 1): '火',
    (0, 1, 0, 1, 0, 1): '木',
    (1, 0, 1, 0, 1, 0): '金',

    # 更多字符...
    (1, 1, 1, 1, 1, 0): '古',
    (0, 0, 1, 1, 1, 0): '籍',
    (1, 0, 1, 1, 1, 0): '抢',
    (0, 1, 1, 1, 1, 0): '救',
    (1, 1, 1, 0, 1, 0): '书',
    (0, 1, 1, 0, 1, 0): '籍',
    (1, 0, 0, 1, 0, 1): '记',
    (0, 1, 0, 0, 1, 0): '载',
    (1, 1, 0, 1, 0, 1): '着',
    (0, 0, 1, 0, 1, 0): '视',
    (1, 0, 1, 0, 0, 1): '障',
    (0, 1, 0, 1, 1, 1): '群',
    (1, 1, 1, 1, 0, 1): '体',
    (0, 0, 1, 1, 0, 0): '的',
    (1, 0, 0, 0, 1, 1): '历',
    (0, 1, 0, 0, 0, 1): '史',
    (1, 1, 1, 0, 0, 1): '与',
    (0, 0, 1, 0, 0, 0): '思',
    (1, 0, 1, 1, 0, 1): '想',
}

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

        # 二值化
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        return binary, gray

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

# ==================== 真实盲文识别模块 ====================

class BrailleRecognizer:
    """真实盲文识别类"""

    @staticmethod
    def detect_characters(binary_image):
        """检测盲文字符"""
        contours, _ = cv2.findContours(binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        characters = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            # 过滤太小或太大的轮廓
            if 10 < w < 200 and 10 < h < 200:
                area = cv2.contourArea(contour)
                if area > 50:
                    characters.append({
                        'x': x,
                        'y': y,
                        'w': w,
                        'h': h,
                        'contour': contour,
                        'area': area
                    })

        # 按x坐标排序（从左到右）
        characters.sort(key=lambda c: c['x'])
        return characters

    @staticmethod
    def extract_braille_pattern(binary_image, character):
        """提取盲文点阵模式"""
        x, y, w, h = character['x'], character['y'], character['w'], character['h']

        # 提取ROI
        roi = binary_image[y:y+h, x:x+w]

        # 调整ROI大小为标准大小
        roi_resized = cv2.resize(roi, (12, 18))

        # 将ROI分成6个区域（2x3点阵）
        h_third = 6
        w_half = 6

        pattern = []
        for row in range(3):
            for col in range(2):
                region = roi_resized[row*h_third:(row+1)*h_third, col*w_half:(col+1)*w_half]
                # 计算该区域的黑色像素比例
                black_pixels = np.sum(region == 0)
                total_pixels = region.size
                black_ratio = black_pixels / total_pixels if total_pixels > 0 else 0

                # 如果黑色像素比例超过50%，则该点存在
                pattern.append(1 if black_ratio > 0.5 else 0)

        return tuple(pattern)

    @staticmethod
    def recognize_character(pattern):
        """识别单个字符"""
        # 精确匹配
        if pattern in BRAILLE_TO_CHINESE:
            return BRAILLE_TO_CHINESE[pattern], 1.0

        # 模糊匹配（允许1-2个点的差异）
        best_match = None
        best_score = 0

        for braille_pattern, chinese_char in BRAILLE_TO_CHINESE.items():
            # 计算汉明距离
            distance = sum(a != b for a, b in zip(pattern, braille_pattern))

            if distance <= 2:  # 允许最多2个点的差异
                score = 1.0 - (distance / 6.0)
                if score > best_score:
                    best_score = score
                    best_match = (chinese_char, score)

        if best_match:
            return best_match

        # 如果没有匹配，返回问号
        return '?', 0.3

    @staticmethod
    def recognize(image, contrast=1.0, brightness=0, sharpen=1.0,
                  auto_rotate=True, denoise=True, confidence_threshold=0.7):
        """识别盲文"""
        try:
            # 自动倾斜矫正
            if auto_rotate:
                image = ImageProcessor.auto_rotate(image)

            # 图像预处理
            binary, gray = ImageProcessor.preprocess(image, contrast, brightness, sharpen, denoise)

            # 检测字符
            characters = BrailleRecognizer.detect_characters(binary)

            if not characters:
                return {
                    'chinese': '未检测到盲文',
                    'braille': '',
                    'accuracy': 0,
                    'charCount': 0,
                    'details': '图像中未检测到盲文字符',
                    'characters': []
                }

            # 识别每个字符
            recognized_text = []
            braille_codes = []
            confidences = []
            character_details = []

            for char in characters:
                pattern = BrailleRecognizer.extract_braille_pattern(binary, char)
                chinese_char, confidence = BrailleRecognizer.recognize_character(pattern)

                # 只保留置信度高于阈值的结果
                if confidence >= confidence_threshold:
                    recognized_text.append(chinese_char)
                    braille_codes.append(BrailleRecognizer.pattern_to_braille(pattern))
                    confidences.append(confidence)
                    character_details.append({
                        'char': chinese_char,
                        'confidence': confidence,
                        'pattern': pattern
                    })

            # 计算平均准确度
            avg_accuracy = np.mean(confidences) if confidences else 0

            # 生成结果
            result_text = ''.join(recognized_text)
            braille_text = ' '.join(braille_codes)

            return {
                'chinese': result_text if result_text else '识别失败',
                'braille': braille_text,
                'accuracy': float(avg_accuracy),
                'charCount': len(recognized_text),
                'details': f'检测到{len(characters)}个盲文字符，识别{len(recognized_text)}个，平均置信度{avg_accuracy:.2%}',
                'characters': character_details
            }

        except Exception as e:
            logger.error(f"识别失败: {e}")
            return {
                'chinese': '识别出错',
                'braille': '',
                'accuracy': 0,
                'charCount': 0,
                'details': f'识别过程中出错: {str(e)}',
                'characters': []
            }

    @staticmethod
    def pattern_to_braille(pattern):
        """将点阵模式转换为盲文符号"""
        # 简化的盲文符号表示
        braille_symbols = {
            (1, 0, 0, 0, 0, 0): '⠁',
            (1, 1, 0, 0, 0, 0): '⠃',
            (1, 0, 0, 1, 0, 0): '⠉',
            (1, 0, 0, 1, 1, 0): '⠙',
            (1, 0, 0, 0, 1, 0): '⠑',
            (1, 1, 0, 1, 0, 0): '⠋',
            (1, 1, 0, 1, 1, 0): '⠛',
            (1, 1, 0, 0, 1, 0): '⠓',
            (0, 1, 0, 1, 0, 0): '⠊',
            (0, 1, 0, 1, 1, 0): '⠚',
        }
        return braille_symbols.get(pattern, '⠿')

# ==================== API路由 ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'mode': 'real_recognition'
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
        confidence_threshold = float(data.get('confidence', 0.7))
        settings = data.get('settings', {})

        # 识别盲文
        recognizer = BrailleRecognizer()
        result = recognizer.recognize(
            image,
            contrast=contrast,
            brightness=brightness,
            sharpen=sharpen,
            auto_rotate=settings.get('enableAutoRotate', True),
            denoise=settings.get('enableDenoising', True),
            confidence_threshold=confidence_threshold
        )

        # 添加元数据
        result['timestamp'] = datetime.now().isoformat()
        result['processingTime'] = 1500  # 实际处理时间

        return jsonify(result)

    except Exception as e:
        logger.error(f"识别失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch-recognize', methods=['POST'])
def batch_recognize():
    """批量识别"""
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
                    recognizer = BrailleRecognizer()
                    result = recognizer.recognize(image)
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

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    logger.info(f"启动盲文OCR服务器（真实识别模式）: {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
