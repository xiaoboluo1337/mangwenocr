# 双拼盲文识别系统

基于Python和OpenCV的盲文识别Web应用，可以从图片中识别双拼盲文并输出文本。

## 功能特点

- **图片识别**: 上传盲文图片，自动识别并提取文本
- **实时预览**: 显示原始图片和检测可视化结果
- **置信度评估**: 提供识别结果的置信度评分
- **文本转换**: 支持文本与盲文互转
- **可视化展示**: 展示识别过程的详细信息
- **可扩展训练**: 支持机器学习模型训练和优化

## 系统架构

```
braille_recognition/
├── app.py                 # Flask主应用
├── config.py              # 配置文件
├── recognition/
│   ├── detector.py        # 盲文检测器 (OpenCV)
│   ├── recognizer.py      # 盲文识别器
│   └── braille_map.py     # 盲文字符映射表
├── data/
│   ├── generate_samples.py # 样本生成器
│   └── train_model.py     # 模型训练脚本
├── static/
│   ├── css/style.css      # 样式文件
│   ├── js/main.js         # 前端逻辑
│   ├── uploads/           # 上传的图片
│   └── temp/             # 临时文件
├── templates/
│   └── index.html         # 主页面
└── requirements.txt       # 依赖包
```

## 安装步骤

1. 创建虚拟环境（推荐）
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 运行应用
```bash
python app.py
```

4. 打开浏览器访问 http://localhost:5000

## 使用说明

### 1. 识别盲文图片

1. 点击上传区域或拖拽图片到指定位置
2. 等待系统处理
3. 查看识别结果和置信度
4. 复制或转换识别文本

### 2. 辅助工具

- **文本转盲文**: 输入中文文本，转换为盲文符号
- **盲文转文本**: 输入盲文符号，转换为可读文本

## 盲文字符说明

标准盲文采用6点制，编号如下：
```
  点1   点4
  点2   点5
  点3   点6
```

例如：
- 点1 → a
- 点1、2 → b
- 点1、4 → c
- 点1、4、5 → d

## 自定义配置

修改 `config.py` 文件：

```python
# 图像处理参数
TARGET_DPI = 300          # 目标DPI
MIN_DOT_SIZE = 5          # 最小点大小（像素）
MAX_DOT_SIZE = 50         # 最大点大小（像素）
BINARY_THRESHOLD = 127    # 二值化阈值

# 识别参数
CONFIDENCE_THRESHOLD = 0.7 # 置信度阈值
```

## 训练自定义模型

1. 准备标注好的盲文图片，按字符分类存放
2. 运行样本生成器创建测试数据：
```bash
python data/generate_samples.py
```

3. 训练模型：
```bash
python data/train_model.py
```

## 注意事项

- 图片质量会影响识别准确率，建议使用清晰、高对比度的图片
- 盲文点应清晰可辨，避免模糊或断裂
- 图片背景最好是浅色，便于点阵检测

## 依赖环境

- Python 3.8+
- Flask 2.0+
- OpenCV 4.5+
- NumPy 1.20+
- scikit-learn 1.0+

## License

MIT License
