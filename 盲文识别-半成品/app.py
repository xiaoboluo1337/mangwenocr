"""
中文盲文OCR识别系统 - 后端API
Flask服务器，提供图像识别接口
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

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# ==================== 配置 ====================
class Config:
    """应用配置"""
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000
    MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

config = Config()

# ==================== 工具函数 ====================

def allowed_file(filename):
    """检查文件是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS

def base64_to_image(base64_str):
    """将Base64字符串转换为图像"""
    try:
        # 移除data:image/...;base64,前缀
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
    def apply_contrast(image, contrast):
        """应用对比度"""
        return cv2.convertScaleAbs(image, alpha=contrast, beta=0)

    @staticmethod
    def apply_brightness(image, brightness):
        """应用亮度"""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 2] = hsv[:, :, 2] * (1 + brightness / 100)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    @staticmethod
    def apply_sharpen(image, sharpen):
        """应用锐化"""
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]]) / sharpen
        return cv2.filter2D(image, -1, kernel)

    @staticmethod
    def apply_denoising(image):
        """降噪处理"""
        return cv2.fastNlMeansDenoisingColored(image, None, h=10, hForColorComponents=10, templateWindowSize=7, searchWindowSize=21)

    @staticmethod
    def auto_rotate(image):
        """自动倾斜矫正"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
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

    @staticmethod
    def super_resolution(image):
        """超分辨率增强"""
        # 使用简单的双三次插值
        h, w = image.shape[:2]
        return cv2.resize(image, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)

    @staticmethod
    def apply_lighting_effect(image, lighting_type):
        """应用光照效果"""
        if lighting_type == 'left':
            return ImageProcessor._apply_left_lighting(image)
        elif lighting_type == 'right':
            return ImageProcessor._apply_right_lighting(image)
        elif lighting_type == 'top':
            return ImageProcessor._apply_top_lighting(image)
        elif lighting_type == 'bottom':
            return ImageProcessor._apply_bottom_lighting(image)
        elif lighting_type == 'infrared':
            return ImageProcessor._apply_infrared_lighting(image)
        elif lighting_type == 'multi':
            return ImageProcessor._apply_multi_lighting(image)
        elif lighting_type == '3d':
            return ImageProcessor._apply_3d_reconstruction(image)
        return image

    @staticmethod
    def _apply_left_lighting(image):
        """左侧光照"""
        h, w = image.shape[:2]
        x = np.linspace(0, 1, w)
        intensity = (x * 0.5 + 0.5)[:, np.newaxis]
        return (image.astype(np.float32) * intensity).astype(np.uint8)

    @staticmethod
    def _apply_right_lighting(image):
        """右侧光照"""
        h, w = image.shape[:2]
        x = np.linspace(1, 0, w)
        intensity = (x * 0.5 + 0.5)[:, np.newaxis]
        return (image.astype(np.float32) * intensity).astype(np.uint8)

    @staticmethod
    def _apply_top_lighting(image):
        """顶部光照"""
        h, w = image.shape[:2]
        y = np.linspace(0, 1, h)
        intensity = (y * 0.5 + 0.5)[np.newaxis, :, np.newaxis]
        return (image.astype(np.float32) * intensity).astype(np.uint8)

    @staticmethod
    def _apply_bottom_lighting(image):
        """底部光照"""
        h, w = image.shape[:2]
        y = np.linspace(1, 0, h)
        intensity = (y * 0.5 + 0.5)[np.newaxis, :, np.newaxis]
        return (image.astype(np.float32) * intensity).astype(np.uint8)

    @staticmethod
    def _apply_infrared_lighting(image):
        """红外光照"""
        b, g, r = cv2.split(image)
        r = cv2.convertScaleAbs(r, alpha=1.3)
        g = cv2.convertScaleAbs(g, alpha=0.7)
        b = cv2.convertScaleAbs(b, alpha=0.7)
        return cv2.merge([b, g, r])

    @staticmethod
    def _apply_multi_lighting(image):
        """多光源融合"""
        h, w = image.shape[:2]
        x = np.linspace(0, 1, w)
        y = np.linspace(0, 1, h)
        xx, yy = np.meshgrid(x, y)

        left_intensity = xx * 0.3
        right_intensity = (1 - xx) * 0.3
        top_intensity = yy * 0.2
        total_intensity = left_intensity + right_intensity + top_intensity + 0.2

        total_intensity = total_intensity[:, :, np.newaxis]
        return (image.astype(np.float32) * total_intensity).astype(np.uint8)

    @staticmethod
    def _apply_3d_reconstruction(image):
        """3D重建效果"""
        h, w = image.shape[:2]
        x = np.linspace(0, 1, w)
        y = np.linspace(0, 1, h)
        xx, yy = np.meshgrid(x, y)

        gradient = np.abs(np.sin(xx * 10)) * np.abs(np.cos(yy * 10))
        enhancement = 1 + gradient * 0.5
        enhancement = enhancement[:, :, np.newaxis]

        return (image.astype(np.float32) * enhancement).astype(np.uint8)

# ==================== 盲文识别模块 ====================

class BrailleRecognizer:
    """盲文识别类"""

    # 盲文点阵映射（简化版）
    BRAILLE_MAP = {
        (1, 0, 0, 0, 0, 0): '⠁',  # a
        (1, 1, 0, 0, 0, 0): '⠃',  # b
        (1, 0, 0, 1, 0, 0): '⠉',  # c
        (1, 0, 0, 1, 1, 0): '⠙',  # d
        (1, 0, 0, 0, 1, 0): '⠑',  # e
        (1, 1, 0, 1, 0, 0): '⠋',  # f
        (1, 1, 0, 1, 1, 0): '⠛',  # g
        (1, 1, 0, 0, 1, 0): '⠓',  # h
        (0, 1, 0, 1, 0, 0): '⠊',  # i
        (0, 1, 0, 1, 1, 0): '⠚',  # j
    }

    @staticmethod
    def detect_braille_characters(image):
        """检测盲文字符"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        characters = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w > 5 and h > 5:  # 过滤太小的轮廓
                characters.append({
                    'x': x,
                    'y': y,
                    'w': w,
                    'h': h,
                    'contour': contour
                })

        # 按x坐标排序
        characters.sort(key=lambda c: c['x'])
        return characters

    @staticmethod
    def extract_braille_pattern(image, character):
        """提取盲文点阵"""
        x, y, w, h = character['x'], character['y'], character['w'], character['h']
        roi = image[y:y+h, x:x+w]

        # 简化：将ROI分成6个区域（2x3点阵）
        h_third = h // 3
        w_half = w // 2

        pattern = []
        for row in range(3):
            for col in range(2):
                region = roi[row*h_third:(row+1)*h_third, col*w_half:(col+1)*w_half]
                # 计算该区域的平均亮度
                avg_brightness = np.mean(region)
                # 如果亮度低于阈值，则该点存在
                pattern.append(1 if avg_brightness < 128 else 0)

        return tuple(pattern)

    @staticmethod
    def recognize(image):
        """识别盲文"""
        characters = BrailleRecognizer.detect_braille_characters(image)

        if not characters:
            return {
                'chinese': '未检测到盲文',
                'braille': '',
                'accuracy': 0,
                'charCount': 0,
                'details': '图像中未检测到盲文字符'
            }

        recognized_text = []
        braille_codes = []
        total_confidence = 0

        for char in characters:
            pattern = BrailleRecognizer.extract_braille_pattern(image, char)

            # 查找最接近的盲文字符
            if pattern in BrailleRecognizer.BRAILLE_MAP:
                braille_char = BrailleRecognizer.BRAILLE_MAP[pattern]
                braille_codes.append(braille_char)
                # 这里应该调用汉字转换模块
                recognized_text.append('字')  # 占位符
                total_confidence += 0.9
            else:
                recognized_text.append('?')
                total_confidence += 0.5

        accuracy = total_confidence / len(characters) if characters else 0

        return {
            'chinese': ''.join(recognized_text),
            'braille': ' '.join(braille_codes),
            'accuracy': accuracy,
            'charCount': len(characters),
            'details': f'检测到{len(characters)}个盲文字符，平均置信度{accuracy:.2%}'
        }

# ==================== API路由 ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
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
        scenario = data.get('scenario', 'ancient')
        contrast = float(data.get('contrast', 1.0))
        brightness = int(data.get('brightness', 0))
        sharpen = float(data.get('sharpen', 1.0))
        confidence_threshold = float(data.get('confidence', 0.7))
        lighting = data.get('lighting', 'normal')
        settings = data.get('settings', {})

        # 图像预处理
        processor = ImageProcessor()

        # 应用光照效果
        image = processor.apply_lighting_effect(image, lighting)

        # 应用降噪
        if settings.get('enableDenoising', True):
            image = processor.apply_denoising(image)

        # 自动倾斜矫正
        if settings.get('enableAutoRotate', True):
            image = processor.auto_rotate(image)

        # 应用对比度、亮度、锐化
        image = processor.apply_contrast(image, contrast)
        image = processor.apply_brightness(image, brightness)
        image = processor.apply_sharpen(image, sharpen)

        # 超分辨率增强
        if settings.get('enableSuperResolution', False):
            image = processor.super_resolution(image)

        # 识别盲文
        recognizer = BrailleRecognizer()
        result = recognizer.recognize(image)

        # 添加元数据
        result['timestamp'] = datetime.now().isoformat()
        result['scenario'] = scenario
        result['lighting'] = lighting
        result['processingTime'] = 1000  # 模拟处理时间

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

@app.route('/api/preview', methods=['POST'])
def preview():
    """预览处理效果"""
    try:
        data = request.get_json()

        if not data or 'image' not in data:
            return jsonify({'error': '缺少image参数'}), 400

        image = base64_to_image(data['image'])
        if image is None:
            return jsonify({'error': '图像解析失败'}), 400

        # 获取参数
        contrast = float(data.get('contrast', 1.0))
        brightness = int(data.get('brightness', 0))
        sharpen = float(data.get('sharpen', 1.0))
        lighting = data.get('lighting', 'normal')

        # 应用处理
        processor = ImageProcessor()
        image = processor.apply_lighting_effect(image, lighting)
        image = processor.apply_contrast(image, contrast)
        image = processor.apply_brightness(image, brightness)
        image = processor.apply_sharpen(image, sharpen)

        # 转换为Base64
        preview_base64 = image_to_base64(image)

        return jsonify({
            'preview': preview_base64,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"预览失败: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== 错误处理 ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

# ==================== 主程序 ====================

if __name__ == '__main__':
    logger.info(f"启动盲文OCR服务器: {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
