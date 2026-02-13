# -*- coding: utf-8 -*-
"""
模型训练脚本 - 用于训练盲文识别模型
"""

import os
import numpy as np
import cv2
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib
import json
from typing import List, Tuple, Dict
from config import SAMPLES_FOLDER, BASE_DIR


class BrailleModelTrainer:
    """盲文识别模型训练器"""

    def __init__(self):
        self.model = None
        self.label_map = {}
        self.reverse_label_map = {}

    def extract_features(self, image: np.ndarray) -> np.ndarray:
        """提取图像特征"""
        # 调整大小
        img = cv2.resize(image, (64, 64))

        # 转换为灰度图
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img.copy()

        # 展平
        features = gray.flatten()

        # 归一化
        features = features / 255.0

        return features

    def load_samples(self, samples_dir: str = SAMPLES_FOLDER) -> Tuple[np.ndarray, np.ndarray]:
        """
        加载样本数据

        期望目录结构:
        samples_dir/
            a/
                a_001.png
                a_002.png
                ...
            b/
                ...
            ...
        """
        X = []
        y = []

        if not os.path.exists(samples_dir):
            print(f"样本目录不存在: {samples_dir}")
            return np.array(X), np.array(y)

        # 遍历所有类别目录
        for label in os.listdir(samples_dir):
            label_dir = os.path.join(samples_dir, label)

            if not os.path.isdir(label_dir):
                continue

            self.label_map[label] = len(self.label_map)
            self.reverse_label_map[len(self.label_map) - 1] = label

            # 遍历该类别下所有图片
            for filename in os.listdir(label_dir):
                if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    continue

                filepath = os.path.join(label_dir, filename)

                # 读取图片
                img = cv2.imread(filepath)
                if img is None:
                    continue

                # 提取特征
                features = self.extract_features(img)
                X.append(features)
                y.append(self.label_map[label])

        return np.array(X), np.array(y)

    def create_synthetic_samples(self, patterns: Dict[str, List[int]],
                                  samples_per_pattern: int = 20) -> Tuple[np.ndarray, np.ndarray]:
        """
        创建合成样本（用于没有足够真实样本时）
        """
        X = []
        y = []

        for pattern_idx, (char, points) in enumerate(patterns.items()):
            for i in range(samples_per_pattern):
                # 创建基础图像
                img = np.random.randint(240, 256, (100, 60, 3), dtype=np.uint8)

                # 绘制点
                for point in points:
                    row = (point - 1) // 2
                    col = (point - 1) % 2

                    x = 15 + col * 25
                    y_pos = 20 + row * 30

                    # 添加随机噪声
                    radius = np.random.randint(8, 12)
                    cv2.circle(img, (x, y_pos), radius, np.random.randint(0, 30), -1)

                # 添加背景噪声
                noise = np.random.randint(0, 20, img.shape, dtype=np.uint8)
                img = cv2.add(img, noise)

                # 提取特征
                features = self.extract_features(img)
                X.append(features)
                y.append(pattern_idx)

        return np.array(X), np.array(y)

    def train(self, X: np.ndarray, y: np.ndarray,
              model_path: str = None,
              test_size: float = 0.2):
        """训练模型"""
        if len(X) == 0:
            print("没有训练数据!")
            return None

        # 分割数据
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        print(f"训练样本数: {len(X_train)}")
        print(f"测试样本数: {len(X_test)}")

        # 训练随机森林
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )

        self.model.fit(X_train, y_train)

        # 评估
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"\n模型准确率: {accuracy:.4f}")
        print("\n分类报告:")
        print(classification_report(y_test, y_pred,
                                    target_names=[self.reverse_label_map[i]
                                                 for i in range(len(self.reverse_label_map))]))

        # 保存模型
        if model_path is None:
            model_path = os.path.join(BASE_DIR, 'models', 'braille_model.pkl')

        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(self.model, model_path)

        # 保存标签映射
        label_path = model_path.replace('.pkl', '_labels.json')
        with open(label_path, 'w', encoding='utf-8') as f:
            json.dump({
                'label_map': self.label_map,
                'reverse_label_map': {str(k): v for k, v in self.reverse_label_map.items()}
            }, f, ensure_ascii=False)

        print(f"\n模型已保存到: {model_path}")
        print(f"标签映射已保存到: {label_path}")

        return self.model

    def load_model(self, model_path: str = None) -> bool:
        """加载已训练的模型"""
        if model_path is None:
            model_path = os.path.join(BASE_DIR, 'models', 'braille_model.pkl')

        if not os.path.exists(model_path):
            return False

        self.model = joblib.load(model_path)

        # 加载标签映射
        label_path = model_path.replace('.pkl', '_labels.json')
        if os.path.exists(label_path):
            with open(label_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.label_map = data.get('label_map', {})
                self.reverse_label_map = {int(k): v for k, v in data.get('reverse_label_map', {}).items()}

        return True

    def predict(self, image: np.ndarray) -> Tuple[str, float]:
        """预测单个图像"""
        if self.model is None:
            if not self.load_model():
                return "模型未加载", 0.0

        features = self.extract_features(image)
        features = features.reshape(1, -1)

        prediction = self.model.predict(features)[0]
        probabilities = self.model.predict_proba(features)[0]

        confidence = probabilities[prediction]
        label = self.reverse_label_map.get(prediction, "Unknown")

        return label, confidence


def main():
    """主函数"""
    trainer = BrailleModelTrainer()

    # 尝试加载样本
    X, y = trainer.load_samples()

    if len(X) == 0:
        print("使用合成样本进行训练...")

        # 定义基本字符的点序
        patterns = {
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
        }

        X, y = trainer.create_synthetic_samples(patterns, samples_per_class=50)

    # 训练
    trainer.train(X, y)


if __name__ == '__main__':
    main()
