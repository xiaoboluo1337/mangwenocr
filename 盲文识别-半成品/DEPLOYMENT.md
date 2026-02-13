# 部署指南

## 🚀 生产环境部署

### 方案1：使用Docker（推荐）

#### 前置要求
- Docker 20.10+
- Docker Compose 1.29+

#### 部署步骤

1. **构建镜像**
```bash
docker build -t braille-ocr:latest .
```

2. **启动容器**
```bash
docker-compose up -d
```

3. **验证部署**
```bash
curl http://localhost:5000/api/health
```

4. **查看日志**
```bash
docker-compose logs -f braille-ocr-api
```

5. **停止服务**
```bash
docker-compose down
```

### 方案2：使用Gunicorn（生产级）

#### 安装Gunicorn
```bash
pip install gunicorn
```

#### 启动服务
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

参数说明：
- `-w 4`: 4个工作进程
- `-b 0.0.0.0:5000`: 绑定到所有网卡的5000端口

#### 使用Systemd管理（Linux）

创建 `/etc/systemd/system/braille-ocr.service`:
```ini
[Unit]
Description=Braille OCR Service
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/braille-ocr
ExecStart=/usr/local/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl start braille-ocr
sudo systemctl enable braille-ocr
```

### 方案3：使用Nginx反向代理

#### 安装Nginx
```bash
# Ubuntu/Debian
sudo apt-get install nginx

# CentOS/RHEL
sudo yum install nginx
```

#### 配置Nginx

编辑 `/etc/nginx/sites-available/braille-ocr`:
```nginx
upstream braille_ocr_backend {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name your-domain.com;

    # 重定向到HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL证书配置
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # 安全头
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;

    # 前端文件
    location / {
        root /var/www/braille-ocr;
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api/ {
        proxy_pass http://braille_ocr_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # 静态文件缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/braille-ocr /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 方案4：云平台部署

#### AWS Elastic Beanstalk
```bash
# 安装EB CLI
pip install awsebcli

# 初始化
eb init -p python-3.9 braille-ocr

# 创建环境
eb create braille-ocr-env

# 部署
eb deploy

# 查看日志
eb logs
```

#### Heroku
```bash
# 安装Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# 登录
heroku login

# 创建应用
heroku create braille-ocr

# 部署
git push heroku main

# 查看日志
heroku logs --tail
```

#### 阿里云函数计算
参考：https://help.aliyun.com/document_detail/51783.html

## 📊 性能优化

### 1. 数据库优化
```python
# 使用连接池
from flask_sqlalchemy import SQLAlchemy
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}
```

### 2. 缓存优化
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/recognize')
@cache.cached(timeout=300)
def recognize():
    pass
```

### 3. 图像处理优化
```python
# 使用GPU加速
import torch
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
```

### 4. 并发处理
```python
# 使用Celery处理异步任务
from celery import Celery
celery = Celery(app.name, broker='redis://localhost:6379')
```

## 🔒 安全配置

### 1. HTTPS/SSL
```bash
# 使用Let's Encrypt获取免费证书
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d your-domain.com
```

### 2. 防火墙配置
```bash
# Ubuntu/Debian
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. 环境变量安全
```bash
# 使用密钥管理服务
export API_KEY=$(aws secretsmanager get-secret-value --secret-id braille-ocr-api-key)
```

### 4. 速率限制
```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/api/recognize')
@limiter.limit("10 per minute")
def recognize():
    pass
```

## 📈 监控和日志

### 1. 日志配置
```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler('logs/app.log', maxBytes=10485760, backupCount=10)
handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s: %(message)s'))
app.logger.addHandler(handler)
```

### 2. 性能监控
```bash
# 使用Prometheus
pip install prometheus-flask-exporter

# 访问指标
curl http://localhost:5000/metrics
```

### 3. 错误追踪
```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()]
)
```

## 🔄 持续集成/部署

### GitHub Actions示例
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build and push Docker image
        run: |
          docker build -t braille-ocr:latest .
          docker push your-registry/braille-ocr:latest
      - name: Deploy to production
        run: |
          ssh user@server 'cd /opt/braille-ocr && docker-compose pull && docker-compose up -d'
```

## 📋 检查清单

部署前请确认：

- [ ] 所有依赖已安装
- [ ] 环境变量已配置
- [ ] 数据库已初始化
- [ ] SSL证书已配置
- [ ] 防火墙规则已设置
- [ ] 备份策略已制定
- [ ] 监控告警已配置
- [ ] 日志收集已启用
- [ ] 性能测试已通过
- [ ] 安全审计已完成

## 🆘 故障恢复

### 自动备份
```bash
# 每天凌晨2点备份
0 2 * * * /opt/braille-ocr/backup.sh
```

### 快速恢复
```bash
# 恢复数据
docker-compose exec braille-ocr-api python restore.py --backup-date 2024-01-01
```

---

**更新时间**：2024年1月
