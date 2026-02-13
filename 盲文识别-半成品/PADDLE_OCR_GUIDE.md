# PaddleOCR集成版 - 安装和使用指南

## 🎯 概述

这个版本集成了**PaddleOCR**，可以真实识别图片中的文字。

---

## 📦 安装步骤

### 第1步：安装PaddleOCR

打开命令提示符，运行：

```bash
cd D:\桌面\claude
pip install paddleocr paddlepaddle
```

**国内用户可以使用镜像加速：**
```bash
pip install paddleocr paddlepaddle -i https://pypi.tsinghua.edu.cn/simple
```

### 第2步：验证安装

```bash
python -c "from paddleocr import PaddleOCR; print('✓ PaddleOCR安装成功')"
```

### 第3步：更新requirements.txt

```bash
pip install -r requirements.txt
```

---

## 🚀 使用步骤

### 第1步：启动后端

```bash
cd D:\桌面\claude
python app_paddle.py
```

等待看到：
```
Running on http://localhost:5000
✓ PaddleOCR模型加载成功
```

### 第2步：打开前端

双击打开：
```
D:\桌面\claude\braille_ocr_real.html
```

### 第3步：上传图片并识别

1. 上传任何包含文字的图片
2. 调整参数（可选）
3. 点击"🚀 开始识别"
4. 查看真实识别结果

---

## 📊 工作流程

```
上传图片
  ↓
HTML发送到后端
  ↓
PaddleOCR处理图像
  ↓
返回识别的文字
  ↓
显示结果
```

---

## ⚙️ 文件说明

| 文件 | 说明 |
|------|------|
| app_paddle.py | 集成PaddleOCR的后端（推荐使用） |
| braille_ocr_real.html | 前端界面 |
| app.py | 原版后端 |
| app_real.py | 改进版后端 |

---

## 🔧 常见问题

### Q1: 安装PaddleOCR很慢

**A:** 使用国内镜像：
```bash
pip install paddleocr paddlepaddle -i https://pypi.tsinghua.edu.cn/simple
```

### Q2: 模型下载很慢

**A:** 首次运行会自动下载模型（约200MB），请耐心等待。

### Q3: 识别结果不准确

**A:**
1. 调整对比度和锐化参数
2. 确保图片清晰
3. 降低置信度阈值

### Q4: 内存占用很大

**A:** PaddleOCR需要较多内存，建议：
- 关闭其他应用
- 使用GPU加速（如果有NVIDIA显卡）

---

## 💡 性能优化

### 启用GPU加速（可选）

如果你有NVIDIA显卡，可以启用GPU加速：

```bash
pip install paddlepaddle-gpu
```

这会大幅提升识别速度。

---

## ✨ 现在你可以

✅ 真实识别图片中的文字
✅ 支持中文、英文等多种语言
✅ 处理各种图像质量
✅ 获得准确的识别结果

---

**立即开始使用！** 🎉
