# 部署流程

## 1. 部署概述

本文档介绍曲线提取器在不同环境下的部署方案。

## 2. 本地开发环境部署

### 2.1 标准部署

```bash
# 1. 克隆项目
git clone <repository_url>
cd py_cureve_extractor

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 验证安装
python curve_extractor.py --help
```

### 2.2 开发模式部署

```bash
# 安装开发依赖
pip install -r requirements.txt
pip install black flake8 mypy pytest

# 运行测试
pytest tests/

# 代码格式化
black curve_extractor.py

# 代码检查
flake8 curve_extractor.py
```

## 3. 服务器部署

### 3.1 系统要求

| 组件 | 要求 |
|------|------|
| 操作系统 | Linux (Ubuntu 20.04+ / CentOS 7+) |
| Python | 3.8+ |
| 内存 | 2GB+ |
| 磁盘 | 1GB+ |

### 3.2 部署步骤

#### 步骤1: 系统准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和依赖
sudo apt install -y python3.10 python3.10-venv python3-pip

# 创建应用目录
sudo mkdir -p /opt/curve_extractor
sudo chown $USER:$USER /opt/curve_extractor
```

#### 步骤2: 部署应用

```bash
# 复制项目文件
cp -r . /opt/curve_extractor/

# 进入应用目录
cd /opt/curve_extractor

# 创建虚拟环境
python3.10 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install --upgrade pip
pip install -r requirements.txt
```

#### 步骤3: 配置环境变量

```bash
# 创建环境变量文件
cat > /opt/curve_extractor/.env << EOF
PYTHONPATH=/opt/curve_extractor
EOF
```

#### 步骤4: 创建系统服务（可选）

```bash
# 创建systemd服务文件
sudo cat > /etc/systemd/system/curve_extractor.service << EOF
[Unit]
Description=Curve Extractor Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/curve_extractor
Environment="PATH=/opt/curve_extractor/venv/bin"
ExecStart=/opt/curve_extractor/venv/bin/python curve_extractor.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

# 重载systemd
sudo systemctl daemon-reload

# 启用服务
sudo systemctl enable curve_extractor
```

## 4. Docker部署

### 4.1 Dockerfile

创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY curve_extractor.py .
COPY run_batch.sh .

# 设置权限
RUN chmod +x run_batch.sh

# 设置入口点
ENTRYPOINT ["python", "curve_extractor.py"]
CMD ["--help"]
```

### 4.2 构建镜像

```bash
# 构建镜像
docker build -t curve-extractor:1.0.0 .

# 查看镜像
docker images curve-extractor
```

### 4.3 运行容器

```bash
# 基本运行
docker run --rm curve-extractor:1.0.0 --help

# 挂载目录运行
docker run --rm \
    -v $(pwd)/test:/app/test \
    -v $(pwd)/output:/app/output \
    curve-extractor:1.0.0 \
    test/fig1.png \
    --xmin 4 --xmax 5 --xstep 0.25 \
    --ymin -1 --ymax 4 --ystep 1 \
    --samples 200
```

### 4.4 Docker Compose

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  curve-extractor:
    build: .
    image: curve-extractor:1.0.0
    volumes:
      - ./test:/app/test
      - ./output:/app/output
    command: >
      test/fig1.png
      --xmin 4 --xmax 5 --xstep 0.25
      --ymin -1 --ymax 4 --ystep 1
      --samples 200
```

运行：

```bash
docker-compose up
```

## 5. Web API部署

### 5.1 Flask API封装

创建 `api.py`:

```python
from flask import Flask, request, jsonify, send_file
from curve_extractor import CurveExtractor
import tempfile
import os

app = Flask(__name__)

@app.route('/api/extract', methods=['POST'])
def extract():
    # 获取参数
    image = request.files['image']
    params = {
        'x_min': float(request.form['xmin']),
        'x_max': float(request.form['xmax']),
        'x_step': float(request.form['xstep']),
        'y_min': float(request.form['ymin']),
        'y_max': float(request.form['ymax']),
        'y_step': float(request.form['ystep']),
        'num_samples': int(request.form.get('samples', 100)),
        'adaptive_sampling': request.form.get('adaptive', 'false').lower() == 'true'
    }
    
    # 保存临时文件
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        image.save(f.name)
        image_path = f.name
    
    try:
        # 处理图像
        extractor = CurveExtractor(image_path, **params)
        if not extractor.process():
            return jsonify({'error': 'Processing failed'}), 500
        
        # 返回结果
        result = {
            'curves': {},
            'validation': extractor.validation_results
        }
        
        for color, points in extractor.curves.items():
            result['curves'][color] = {
                'points': points,
                'count': len(points)
            }
        
        return jsonify(result)
    
    finally:
        os.unlink(image_path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### 5.2 Gunicorn部署

```bash
# 安装Gunicorn
pip install gunicorn

# 启动服务
gunicorn -w 4 -b 0.0.0.0:5000 api:app
```

### 5.3 Nginx配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # 文件上传大小限制
        client_max_body_size 10M;
    }
}
```

## 6. 云平台部署

### 6.1 AWS部署

#### 使用EC2

1. 启动EC2实例（Ubuntu 20.04）
2. SSH连接实例
3. 按照服务器部署步骤操作

#### 使用Lambda

创建 `lambda_function.py`:

```python
import json
import tempfile
import os
from curve_extractor import CurveExtractor

def lambda_handler(event, context):
    # 解析参数
    body = json.loads(event['body'])
    
    # 处理图像
    # ... (实现细节)
    
    return {
        'statusCode': 200,
        'body': json.dumps(result)
    }
```

### 6.2 阿里云部署

#### 使用ECS

与AWS EC2部署类似。

#### 使用函数计算

创建函数计算配置文件 `fc_config.json`:

```json
{
    "runtime": "python3.9",
    "handler": "index.handler",
    "memorySize": 512,
    "timeout": 60
}
```

## 7. 监控与日志

### 7.1 日志配置

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('curve_extractor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

### 7.2 性能监控

```python
import time
import functools

def timing_decorator(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logger.info(f"{func.__name__} executed in {end_time - start_time:.2f}s")
        return result
    return wrapper
```

## 8. 安全配置

### 8.1 文件权限

```bash
# 设置适当的文件权限
chmod 750 /opt/curve_extractor
chmod 640 /opt/curve_extractor/*.py
chmod 750 /opt/curve_extractor/venv/bin/*
```

### 8.2 输入验证

```python
import os
from pathlib import Path

def validate_image_path(image_path: str) -> bool:
    """验证图像路径是否安全"""
    # 检查路径是否在允许的目录内
    allowed_dir = Path("/app/test")
    try:
        resolved_path = Path(image_path).resolve()
        resolved_path.relative_to(allowed_dir)
    except ValueError:
        return False
    
    # 检查文件扩展名
    allowed_extensions = {'.png', '.jpg', '.jpeg', '.bmp'}
    if resolved_path.suffix.lower() not in allowed_extensions:
        return False
    
    return True
```

## 9. 备份与恢复

### 9.1 备份脚本

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backup/curve_extractor"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份代码
tar -czf $BACKUP_DIR/code_$DATE.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    /opt/curve_extractor

# 清理旧备份（保留最近7天）
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

### 9.2 恢复步骤

```bash
# 解压备份
tar -xzf /backup/curve_extractor/code_YYYYMMDD_HHMMSS.tar.gz -C /

# 重新安装依赖
cd /opt/curve_extractor
source venv/bin/activate
pip install -r requirements.txt
```
