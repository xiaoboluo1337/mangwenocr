# -*- coding: utf-8 -*-
"""
盲文检测器 - 使用OpenCV检测图像中的盲文点阵
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict
from config import (
    BINARY_THRESHOLD, MIN_DOT_SIZE, MAX_DOT_SIZE,
    BRAILLE_ROWS, BRAILLE_COLS
)


class BrailleDetector:
    """盲文点阵检测器"""

    def __init__(self):
        self.min_dot_size = MIN_DOT_SIZE
        self.max_dot_size = MAX_DOT_SIZE

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """图像预处理"""
        # 转换为灰度图
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # 高斯模糊去噪
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # 自适应阈值二值化
        binary = cv2.adaptiveThreshold(
            blurred, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            11, 2
        )

        return binary

    def find_dots(self, binary: np.ndarray) -> List[Tuple[int, int, int]]:
        """检测盲文点"""
        dots = []

        # 轮廓检测
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < self.min_dot_size ** 2:
                continue

            # 获取最小外接圆
            (x, y), radius = cv2.minEnclosingCircle(contour)
            center = (int(x), int(y))
            radius = int(radius)

            if radius > self.max_dot_size:
                continue

            # 过滤掉不是圆形的轮廓
            perimeter = cv2.arcLength(contour, True)
            if perimeter == 0:
                continue

            circularity = 4 * np.pi * area / (perimeter ** 2)
            if circularity < 0.5:
                continue

            dots.append((center[0], center[1], radius))

        return dots

    def group_dots_to_cells(self, dots: List[Tuple[int, int, int]],
                             expected_cols: int = 2,
                             expected_rows: int = 3) -> List[List[Tuple[int, int, int]]]:
        """将检测到的点分组为盲文方"""
        if len(dots) == 0:
            return []

        # 按Y坐标排序（行）
        dots_sorted = sorted(dots, key=lambda d: d[1])

        # 估计行高度
        y_coords = [d[1] for d in dots_sorted]
        if len(y_coords) > 1:
            y_diff = np.diff(y_coords)
            row_height = np.median(y_diff[y_diff > 0])
            if row_height == 0:
                row_height = 30  # 默认行高
        else:
            row_height = 30

        # 按行分组
        rows = []
        current_row = []
        current_y = None
        tolerance = row_height * 0.5

        for dot in dots_sorted:
            if current_y is None:
                current_row = [dot]
                current_y = dot[1]
            elif abs(dot[1] - current_y) < tolerance:
                current_row.append(dot)
            else:
                rows.append(sorted(current_row, key=lambda d: d[0]))
                current_row = [dot]
                current_y = dot[1]

        if current_row:
            rows.append(sorted(current_row, key=lambda d: d[0]))

        # 过滤不完整的行（每行应该至少有expected_cols个点）
        complete_rows = []
        for row in rows:
            if len(row) >= expected_cols:
                complete_rows.append(row)

        # 将每行分成多个盲文方（每2个点一个方）
        cells = []
        for row in complete_rows:
            # 按X坐标排序
            row_sorted = sorted(row, key=lambda d: d[0])

            # 分组
            for i in range(0, len(row_sorted) - 1, expected_cols):
                if i + expected_cols <= len(row_sorted):
                    cell = row_sorted[i:i + expected_cols]
                    if len(cell) == expected_cols:
                        cells.append(cell)

        return cells

    def extract_dot_pattern(self, cell: List[Tuple[int, int, int]],
                           all_dots: List[Tuple[int, int, int]]) -> List[int]:
        """提取盲文方的点序模式"""
        if not cell:
            return []

        # 计算盲文方的边界
        x_coords = [d[0] for d in cell]
        y_coords = [d[1] for d in cell]

        min_x, max_x = min(x_coords), max(x_coords)
        min_y, max_y = min(y_coords), max(y_coords)

        # 扩展边界
        padding = 10
        min_x -= padding
        max_x += padding
        min_y -= padding
        max_y += padding

        # 判断6个可能的位置点是否存在
        pattern = []
        cell_width = (max_x - min_x) / (BRAILLE_COLS - 1) if BRAILLE_COLS > 1 else 30
        cell_height = 0  # 需要根据其他cell估算

        # 获取所有cell的高度估算
        if len(cell) >= 2:
            cell_height = abs(cell[1][1] - cell[0][1]) if len(cell) >= 2 else 20

        # 估算6个标准位置
        positions = [
            (min_x, min_y),           # 位置1
            (min_x, min_y + cell_height),  # 位置2
            (min_x, min_y + cell_height * 2),  # 位置3
            (max_x, min_y),           # 位置4
            (max_x, min_y + cell_height),    # 位置5
            (max_x, min_y + cell_height * 2), # 位置6
        ]

        # 检查每个位置是否有点
        for i, (px, py) in enumerate(positions, 1):
            found = False
            for dot in all_dots:
                dist = np.sqrt((dot[0] - px) ** 2 + (dot[1] - py) ** 2)
                if dist < cell_width * 0.6:
                    found = True
                    break
            if found:
                pattern.append(i)

        return pattern

    def detect(self, image: np.ndarray) -> Dict:
        """主检测流程"""
        # 预处理
        binary = self.preprocess(image)

        # 检测点
        dots = self.find_dots(binary)

        # 分组
        cells = self.group_dots_to_cells(dots)

        # 提取每个cell的模式
        patterns = []
        for cell in cells:
            pattern = self.extract_dot_pattern(cell, dots)
            if pattern:
                patterns.append(pattern)

        return {
            'dots': dots,
            'cells': cells,
            'patterns': patterns,
            'binary_image': binary
        }

    def visualize_detection(self, image: np.ndarray,
                            detection_result: Dict) -> np.ndarray:
        """可视化检测结果"""
        result = image.copy()

        if len(result.shape) == 2:
            result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)

        # 标记检测到的点
        for dot in detection_result['dots']:
            cv2.circle(result, (dot[0], dot[1]), dot[2],
                     (0, 255, 0), 2)
            cv2.circle(result, (dot[0], dot[1]), 2,
                     (0, 0, 255), -1)

        # 标记盲文方
        colors = [(255, 0, 0), (0, 255, 255), (255, 255, 0),
                  (255, 0, 255), (0, 128, 255), (128, 255, 0)]

        for i, cell in enumerate(detection_result['cells']):
            color = colors[i % len(colors)]
            for dot in cell:
                cv2.circle(result, (dot[0], dot[1]), 5, color, 2)

        return result
