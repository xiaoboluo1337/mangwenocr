# -*- coding: utf-8 -*-
"""
盲文识别器 - 将检测到的盲文点阵转换为文本
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from recognition.braille_map import (
    BRAILLE_MAP, BRAILLE_UNICODE, DOT_PATTERN_MAP,
    get_braille_char, text_to_braille
)


class BrailleRecognizer:
    """盲文识别器"""

    def __init__(self, confidence_threshold: float = 0.7):
        self.confidence_threshold = confidence_threshold
        # 扩展的点模式映射
        self._init_pattern_map()

    def _init_pattern_map(self):
        """初始化点模式到字符的映射"""
        # 完整的点模式映射表
        self.pattern_map = {
            # 单点
            (1,): 'a',
            (2,): 'i',
            (3,): 'o',
            (4,): 'in',
            (5,): None,  # 很少单独使用
            (6,): ',',

            # 双点组合
            (1,2): 'b',
            (1,3): 'm',
            (1,4): 'f',
            (1,5): 'e',
            (1,6): None,

            (2,3): 's',
            (2,4): 'j',
            (2,5): 'r',
            (2,6): 'sh',

            (3,4): None,
            (3,5): 'an',
            (3,6): 'sh',

            (4,5): None,
            (4,6): None,

            (5,6): None,

            # 三点组合
            (1,2,3): 'l',
            (1,2,4): 'f',
            (1,2,5): None,
            (1,2,6): None,

            (1,3,4): 'x',
            (1,3,5): 'n',
            (1,3,6): 'u',

            (1,4,5): 'd',
            (1,4,6): None,

            (1,5,6): None,

            (2,3,4): None,
            (2,3,5): 'ao',
            (2,3,6): 'sh',

            (2,4,5): 'j',
            (2,4,6): None,

            (2,5,6): None,

            (3,4,5): None,
            (3,4,6): None,

            (3,5,6): None,

            (4,5,6): None,

            # 四点组合
            (1,2,3,4): 'ai',
            (1,2,3,5): None,
            (1,2,3,6): None,

            (1,2,4,5): 'g',
            (1,2,4,6): None,

            (1,2,5,6): 'ei',

            (1,3,4,5): None,
            (1,3,4,6): 'y',

            (1,3,5,6): None,

            (1,4,5,6): 'ou',

            (2,3,4,5): 't',
            (2,3,4,6): None,

            (2,3,5,6): None,

            (2,4,5,6): None,

            (3,4,5,6): None,

            # 五点组合
            (1,2,3,4,5): 'q',
            (1,2,3,4,6): None,

            (1,2,3,5,6): None,

            (1,2,4,5,6): None,

            (1,3,4,5,6): None,

            (2,3,4,5,6): None,

            # 六点全满
            (1,2,3,4,5,6): None,
        }

    def recognize_pattern(self, pattern: List[int]) -> Tuple[Optional[str], float]:
        """识别单个点模式"""
        if not pattern:
            return None, 0.0

        # 排序点号
        pattern_tuple = tuple(sorted(pattern))

        # 查表获取字符
        char = self.pattern_map.get(pattern_tuple)

        if char:
            return char, 1.0

        # 尝试反向查找（如果模式不完全匹配）
        for known_pattern, known_char in self.pattern_map.items():
            if known_char and len(known_pattern) == len(pattern_tuple):
                # 计算相似度
                common = set(known_pattern) & set(pattern_tuple)
                similarity = len(common) / len(known_pattern)
                if similarity >= self.confidence_threshold:
                    return known_char, similarity

        return None, 0.0

    def recognize_sequence(self, patterns: List[List[int]]) -> Dict:
        """识别盲文序列"""
        results = []
        confidences = []
        unrecognized = []

        for i, pattern in enumerate(patterns):
            char, confidence = self.recognize_pattern(pattern)

            result_item = {
                'index': i,
                'pattern': pattern,
                'char': char,
                'confidence': confidence
            }

            results.append(result_item)
            confidences.append(confidence)

            if char is None:
                unrecognized.append(i)

        # 生成识别文本
        text = ''.join([r['char'] for r in results if r['char']])

        # 平均置信度
        avg_confidence = np.mean(confidences) if confidences else 0

        return {
            'text': text,
            'results': results,
            'confidence': avg_confidence,
            'unrecognized': unrecognized
        }

    def recognize_from_detection(self, detection_result: Dict) -> Dict:
        """从检测结果直接识别"""
        patterns = detection_result.get('patterns', [])
        return self.recognize_sequence(patterns)

    def post_process(self, text: str) -> str:
        """后处理：清理和优化识别结果"""
        # 移除空白字符
        result = ''.join(text.split())

        # 常见的识别后处理规则
        # 双拼盲文特定的后处理
        replacements = {
            # 修正常见的识别错误
        }

        for old, new in replacements.items():
            result = result.replace(old, new)

        return result

    def add_training_sample(self, pattern: List[int], char: str):
        """添加训练样本（用于在线学习）"""
        pattern_tuple = tuple(sorted(pattern))
        self.pattern_map[pattern_tuple] = char
