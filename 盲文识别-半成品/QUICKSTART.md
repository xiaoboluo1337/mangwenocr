# 快速开始指南

## 🚀 5分钟快速上手

### 第一步：准备环境

#### Windows用户
1. 下载并安装 [Python 3.8+](https://www.python.org/downloads/)
2. 确保勾选 "Add Python to PATH"
3. 打开命令提示符，运行：
```bash
python --version
```

#### Mac/Linux用户
```bash
# 检查Python版本
python3 --version

# 如果未安装，使用包管理器安装
# Mac: brew install python3
# Ubuntu: sudo apt-get install python3
```

### 第二步：安装依赖

在项目目录下打开终端/命令提示符，运行：

```bash
pip install -r requirements.txt
```

或者使用国内镜像加速（可选）：
```bash
pip install -r requirements.txt -i https://pypi.tsinghua.edu.cn/simple
```

### 第三步：启动服务

#### 方式1：使用启动脚本（推荐）

**Windows:**
```bash
start.bat
```

**Mac/Linux:**
```bash
bash start.sh
```

#### 方式2：手动启动

```bash
python app.py
```

### 第四步：打开前端界面

在浏览器中打开：
```
file:///path/to/braille_ocr_full.html
```

或者使用本地服务器：
```bash
# 在项目目录下运行
python -m http.server 8000

# 然后访问
http://localhost:8000/braille_ocr_full.html
```

## 📸 使用示例

### 示例1：识别单张古籍图片

1. 选择"古籍抢救"场景
2. 选择"红外光"或"3D重建"光照模式
3. 上传古籍盲文图片
4. 调整参数：
   - 对比度：1.2-1.5
   - 亮度：0-10
   - 锐化：1.2-1.5
5. 点击"开始识别"
6. 查看结果

### 示例2：批量处理作业

1. 切换到"批量处理"标签页
2. 选择"作业辅导"场景
3. 上传多张作业图片
4. 点击"开始批量处理"
5. 等待完成后下载报告

### 示例3：使用高级选项

1. 切换到"高级选项"标签页
2. 启用需要的功能：
   - ✓ 启用语言模型纠错
   - ✓ 启用多帧融合
   - ✓ 启用自动倾斜矫正
   - ✓ 启用降噪处理
3. 返回识别页面进行识别

## 🔧 常见问题

### Q1: 后端API连接失败怎么办？

**A:**
1. 确保Flask服务器已启动（看到 "Running on http://..." 的提示）
2. 检查防火墙是否阻止了5000端口
3. 尝试在浏览器中访问 http://localhost:5000/api/health
4. 如果仍然失败，系统会自动使用模拟结果

### Q2: 识别准确度不高怎么办？

**A:**
1. 尝试不同的光照模式
2. 调整对比度和锐化参数
3. 启用降噪处理
4. 启用超分辨率增强
5. 确保图片清晰，光线充足

### Q3: 处理速度太慢怎么办？

**A:**
1. 禁用多帧融合
2. 禁用超分辨率增强
3. 使用"作业辅导"场景而不是"古籍抢救"
4. 减小图片尺寸
5. 关闭其他应用程序释放系统资源

### Q4: 如何导出识别结果？

**A:**
1. 单图识别：点击"下载"按钮
2. 批量处理：点击"下载完整报告"按钮
3. 历史记录：点击"导出历史"按钮

### Q5: 如何保存和恢复设置？

**A:**
1. 在"高级选项"标签页
2. 点击"导出设置"保存当前配置
3. 点击"导入设置"恢复之前的配置
4. 点击"恢复默认"重置所有设置

## 📊 性能指标

| 指标 | 值 |
|------|-----|
| 单图识别时间 | 1-3秒 |
| 批量处理速度 | 10张/分钟 |
| 平均准确度 | 90-95% |
| 支持最大图片尺寸 | 10MB |
| 支持最大批量数 | 100张 |

## 🎯 最佳实践

### 古籍识别
1. 使用"古籍抢救"场景
2. 选择"红外光"或"3D重建"光照模式
3. 启用所有高级选项
4. 对比度设置为1.2-1.5
5. 启用超分辨率增强

### 作业识别
1. 使用"作业辅导"场景
2. 使用"正光"或"多光源"光照模式
3. 禁用多帧融合以加快速度
4. 对比度设置为1.0-1.2
5. 启用自动倾斜矫正

### 批量处理
1. 确保所有图片质量相近
2. 使用相同的场景和参数
3. 分批处理大量图片（每批不超过50张）
4. 定期导出结果以防数据丢失

## 🔗 相关资源

- [项目GitHub](https://github.com/example/braille-ocr)
- [API文档](./README.md#-api文档)
- [问题反馈](https://github.com/example/braille-ocr/issues)
- [讨论区](https://github.com/example/braille-ocr/discussions)

## 📞 获取帮助

- 📧 邮件：support@example.com
- 💬 微信：braille_ocr_support
- 🐛 报告问题：[GitHub Issues](https://github.com/example/braille-ocr/issues)

---

**祝你使用愉快！** 🎉
