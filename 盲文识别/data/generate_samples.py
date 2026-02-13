# -*- coding: utf-8 -*-
"""
盲文样本生成器 - 用于生成测试用的盲文图片
"""

import cv2
import numpy as np
import os

from config import SAMPLES_FOLDER
from recognition.braille_map import text_to_braille


class BrailleSampleGenerator:
    """盲文样本图片生成器"""

    def __init__(self,
                 dot_radius: int = 15,
                 dot_spacing_x: int = 30,
                 dot_spacing_y: int = 30,
                 cell_spacing_x: int = 60,
                 cell_spacing_y: int = 60,
                 bg_color: int = 255,
                 dot_color: int = 0):
        self.dot_radius = dot_radius
        self.dot_spacing_x = dot_spacing_x
        self.dot_spacing_y = dot_spacing_y
        self.cell_spacing_x = cell_spacing_x
        self.cell_spacing_y = cell_spacing_y
        self.bg_color = bg_color
        self.dot_color = dot_color

    def draw_dots(self, image: np.ndarray, start_x: int, start_y: int,
                  pattern: list, draw_all: bool = False) -> int:
        """
        绘制盲文点
        pattern: 点序列表，如 [1, 2, 4] 表示1、2、4点凸起
        draw_all: 是否绘制全部6个点（用于调试）
        """
        positions = [
            (start_x, start_y),                    # 点1
            (start_x, start_y + self.dot_spacing_y),   # 点2
            (start_x, start_y + self.dot_spacing_y * 2),  # 点3
            (start_x + self.dot_spacing_x, start_y),   # 点4
            (start_x + self.dot_spacing_x, start_y + self.dot_spacing_y),  # 点5
            (start_x + self.dot_spacing_x, start_y + self.dot_spacing_y * 2),  # 点6
        ]

        for i, (x, y) in enumerate(positions, 1):
            if i in pattern or draw_all:
                cv2.circle(image, (x, y), self.dot_radius, self.dot_color, -1)
            else:
                # 绘制空心圆作为标记
                cv2.circle(image, (x, y), self.dot_radius, (200, 200, 200), 1)

        return self.cell_spacing_x

    def generate_sample(self, text: str, output_path: str = None,
                       show_patterns: bool = False):
        """
        生成盲文样本图片

        Args:
            text: 要转换的文本
            output_path: 输出路径（可选）
            show_patterns: 是否显示点序标记
        """
        # 获取盲文序列
        braille_text = text_to_braille(text)

        # 计算图片尺寸
        char_count = len(braille_text)
        if char_count == 0:
            return None

        # 估算宽度和高度
        img_width = char_count * self.cell_spacing_x + 100
        img_height = self.dot_spacing_y * 2 + 80

        # 创建空白图片
        image = np.full((img_height, img_width, 3),
                        self.bg_color, dtype=np.uint8)

        # 绘制标题
        cv2.putText(image, f"盲文样本: {text[:20]}..." if len(text) > 20 else f"盲文样本: {text}",
                   (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        # 绘制每个字符
        current_x = 50
        for char in braille_text:
            if char == ' ':
                current_x += self.cell_spacing_x
                continue

            # 获取该字符的点序
            pattern = self.get_pattern_for_char(char)

            # 绘制
            self.draw_dots(image, current_x, 60, pattern, show_patterns)
            current_x += self.cell_spacing_x

        # 保存或返回
        if output_path:
            cv2.imwrite(output_path, image)
            return output_path
        return image

    def get_pattern_for_char(self, char: str) -> list:
        """获取字符对应的点序"""
        pattern_map = {
            'a': [1],
            'b': [1, 2],
            'c': [1, 4],
            'd': [1, 4, 5],
            'e': [1, 5],
            'f': [1, 2, 4],
            'g': [1, 2, 4, 5],
            'h': [1, 2, 5],
            'i': [2, 4],
            'j': [2, 4, 5],
            'k': [1, 3],
            'l': [1, 2, 3],
            'm': [1, 3, 4],
            'n': [1, 3, 4, 5],
            'o': [1, 3, 5],
            'p': [1, 2, 3, 4],
            'q': [1, 2, 3, 4, 5],
            'r': [1, 2, 3, 5],
            's': [2, 3, 4],
            't': [2, 3, 4, 5],
            'u': [1, 3, 6],
            'v': [1, 2, 3, 6],
            'w': [2, 4, 5, 6],
            'x': [1, 3, 4, 6],
            'y': [1, 3, 4, 5, 6],
            'z': [1, 3, 5, 6],
            '。': [3, 5, 6],
            '，': [6],
            '；': [3, 6],
            '：': [3, 5],
            '？': [2, 3, 6],
            '！': [3, 5, 6],
            '、': [3],
            '"': [3, 5],
            "'": [3],
            '-': [3, 6],
            # 数字
            '1': [1, 2, 3, 4, 5, 6],  # 数字前缀 + a
            '2': [1, 2, 3, 4, 5, 6],  # 数字前缀 + b
            '3': [1, 2, 3, 4, 5, 6],  # 数字前缀 + c
            '4': [1, 2, 3, 4, 5, 6],  # 数字前缀 + d
            '5': [1, 2, 3, 4, 5, 6],  # 数字前缀 + e
            '6': [1, 2, 3, 4, 5, 6],  # 数字前缀 + f
            '7': [1, 2, 3, 4, 5, 6],  # 数字前缀 + g
            '8': [1, 2, 3, 4, 5, 6],  # 数字前缀 + h
            '9': [1, 2, 3, 4, 5, 6],  # 数字前缀 + i
            '0': [1, 2, 3, 4, 5, 6],  # 数字前缀 + j
        }

        return pattern_map.get(char, [])

    def generate_dataset(self, texts: list, output_dir: str = None):
        """
        批量生成样本集

        Args:
            texts: 文本列表
            output_dir: 输出目录
        """
        if output_dir is None:
            output_dir = SAMPLES_FOLDER

        os.makedirs(output_dir, exist_ok=True)

        generated = []
        for i, text in enumerate(texts):
            filename = f"sample_{i:04d}_{text[:10]}.png"
            filepath = os.path.join(output_dir, filename)
            self.generate_sample(text, filepath)
            generated.append(filepath)
            print(f"Generated: {filepath}")

        return generated


def main():
    """主函数 - 生成测试样本"""
    generator = BrailleSampleGenerator()

    # 测试文本
    test_texts = [
        "你好",
        "盲文识别",
        "abcdefg",
        "学习盲文",
        "Hello World",
        "1234567890",
    ]

    # 生成样本
    os.makedirs(SAMPLES_FOLDER, exist_ok=True)
    generated = generator.generate_dataset(test_texts)

    print(f"\n生成了 {len(generated)} 个样本图片")
    print(f"保存在: {SAMPLES_FOLDER}")


if __name__ == '__main__':
    main()
