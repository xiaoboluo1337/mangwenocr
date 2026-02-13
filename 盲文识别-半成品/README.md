# 中文盲文OCR识别系统 - 完整版

## 🎯 项目概述

这是一个为**超脑AI & Inclusion X融合加速器**项目开发的中文盲文OCR（光学字符识别）系统。该系统能够识别和转换中文盲文，支持两个主要应用场景：

- **古籍抢救**：处理发黄、有霉斑的旧书，进行高精度识别
- **作业辅导**：快速识别学生的盲文作业，方便老师和家长批改

## ✨ 核心功能

### 1. 单图识别
- 📸 支持JPG、PNG、WebP格式图像上传
- 🎨 实时图像预览和处理效果展示
- ⚙️ 灵活的参数调整（对比度、亮度、锐化、置信度）
- 📊 详细的识别结果和统计信息

### 2. 多角度光照模拟
- 💡 8种光照模式：正光、左侧光、右侧光、顶部光、底部光、红外光、多光源、3D重建
- 🔍 帮助突出盲文的凹凸纹理
- 📈 提高识别准确度

### 3. 实时处理预览
- 👁️ 实时显示参数调整的效果
- 🎯 帮助用户找到最佳识别参数
- ⚡ 快速反馈

### 4. 批量处理
- 📦 支持一次上传最多100张图片
- 🚀 自动批量识别
- 📋 生成汇总报告

### 5. 历史记录
- 📝 自动保存所有识别结果
- 🔍 快速查看和恢复历史记录
- 📤 导出为CSV格式

### 6. 高级选项
- 🤖 AI语言模型纠错
- 🔄 多帧融合（提高准确度）
- 🔀 自动倾斜矫正
- 🎨 降噪处理
- 🔬 超分辨率增强
- 💾 设置导入导出

## 🚀 快速开始

### 前置要求
- Python 3.8+
- Node.js 14+ (可选，用于前端开发)
- 现代浏览器（Chrome、Firefox、Safari、Edge）

### 安装步骤

#### 1. 克隆项目
```bash
git clone <项目地址>
cd braille-ocr
```

#### 2. 安装Python依赖
```bash
pip install -r requirements.txt
```

#### 3. 启动后端服务
```bash
python app.py
```

服务器将在 `http://localhost:5000` 启动

#### 4. 打开前端界面
在浏览器中打开 `braille_ocr_full.html` 文件

或者使用本地服务器：
```bash
# 使用Python内置服务器
python -m http.server 8000

# 然后访问 http://localhost:8000/braille_ocr_full.html
```

## 📁 项目结构

```
braille-ocr/
├── braille_ocr_full.html      # 主HTML界面
├── braille_ocr_script.js       # 主JavaScript脚本
├── braille_ocr_batch.js        # 批量处理脚本
├── app.py                      # Flask后端API
├── requirements.txt            # Python依赖
├── README.md                   # 项目说明
├── .env                        # 环境变量配置
└── data/                       # 数据目录
    ├── models/                 # 预训练模型
    ├── history/                # 历史记录
    └── results/                # 识别结果
```

## 🔧 配置说明

### 环境变量 (.env)
```
FLASK_ENV=development
FLASK_DEBUG=True
API_HOST=0.0.0.0
API_PORT=5000
MAX_IMAGE_SIZE=10485760
```

### 前端配置
在 `braille_ocr_script.js` 中修改API地址：
```javascript
const API_URL = 'http://localhost:5000/api';
```

## 📖 使用指南

### 单图识别流程
1. 选择识别场景（古籍抢救或作业辅导）
2. 选择光照模式（可选）
3. 上传盲文图像
4. 调整识别参数
5. 点击"开始识别"
6. 查看识别结果

### 批量处理流程
1. 切换到"批量处理"标签页
2. 上传多张图片
3. 点击"开始批量处理"
4. 等待处理完成
5. 下载完整报告

### 高级选项
- **启用语言模型纠错**：使用AI模型纠正识别错误
- **启用多帧融合**：提高识别准确度（处理时间较长）
- **启用自动倾斜矫正**：自动检测和矫正倾斜的图像
- **启用降噪处理**：去除图像噪声
- **启用超分辨率增强**：处理小字体盲文

## 🎨 光照模式说明

| 模式 | 说明 | 适用场景 |
|------|------|--------|
| 正光 | 均匀照明 | 标准场景 |
| 左侧光 | 从左侧照射 | 突出右侧纹理 |
| 右侧光 | 从右侧照射 | 突出左侧纹理 |
| 顶部光 | 从顶部照射 | 突出底部纹理 |
| 底部光 | 从底部照射 | 突出顶部纹理 |
| 红外光 | 红外增强 | 古籍识别 |
| 多光源 | 多角度融合 | 复杂场景 |
| 3D重建 | 3D纹理增强 | 高精度识别 |

## 📊 API文档

### 识别接口
```
POST /api/recognize
Content-Type: application/json

请求体：
{
  "image": "data:image/png;base64,...",
  "scenario": "ancient|homework",
  "contrast": 1.0,
  "brightness": 0,
  "sharpen": 1.0,
  "confidence": 0.7,
  "lighting": "normal|left|right|top|bottom|infrared|multi|3d",
  "settings": {
    "enableCorrection": true,
    "enableMultiFrame": true,
    "enableAutoRotate": true,
    "enableDenoising": true,
    "enableSuperResolution": false
  }
}

响应：
{
  "chinese": "识别的汉字",
  "braille": "⠠⠮ ⠠⠊ ...",
  "accuracy": 0.94,
  "charCount": 18,
  "details": "识别详情",
  "timestamp": "2024-01-01T12:00:00",
  "processingTime": 1000
}
```

### 批量识别接口
```
POST /api/batch-recognize
Content-Type: application/json

请求体：
{
  "images": ["data:image/png;base64,...", ...]
}

响应：
{
  "total": 10,
  "processed": 10,
  "results": [...]
}
```

### 预览接口
```
POST /api/preview
Content-Type: application/json

请求体：
{
  "image": "data:image/png;base64,...",
  "contrast": 1.0,
  "brightness": 0,
  "sharpen": 1.0,
  "lighting": "normal"
}

响应：
{
  "preview": "data:image/png;base64,...",
  "timestamp": "2024-01-01T12:00:00"
}
```

## 🔍 故障排除

### 问题1：后端API连接失败
**解决方案**：
1. 确保Flask服务器已启动
2. 检查防火墙设置
3. 确认API地址正确

### 问题2：识别准确度低
**解决方案**：
1. 调整光照模式
2. 增加对比度
3. 启用降噪处理
4. 启用超分辨率增强

### 问题3：处理速度慢
**解决方案**：
1. 禁用多帧融合
2. 禁用超分辨率增强
3. 减小图像尺寸
4. 使用快速识别场景

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 📞 联系方式

- 项目主页：[超脑AI & Inclusion X](https://example.com)
- 问题反馈：[GitHub Issues](https://github.com/example/issues)
- 邮件：support@example.com

## 🙏 致谢

感谢所有为这个项目做出贡献的人，以及一加一声波公益组织的支持。

---

**最后更新**：2024年1月
**版本**：1.0.0
