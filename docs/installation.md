# 环境配置指南

## 1. 系统要求

### 1.1 操作系统

| 操作系统 | 支持版本 |
|----------|----------|
| Windows | Windows 10/11 |
| Linux | Ubuntu 18.04+, CentOS 7+ |
| macOS | macOS 10.14+ |

### 1.2 Python版本

- **最低版本**: Python 3.8
- **推荐版本**: Python 3.10+

### 1.3 硬件要求

| 资源 | 最低要求 | 推荐配置 |
|------|----------|----------|
| CPU | 双核 | 四核及以上 |
| 内存 | 2GB | 4GB及以上 |
| 磁盘 | 500MB | 1GB及以上 |

## 2. 依赖库

### 2.1 核心依赖

| 库名 | 版本要求 | 用途 |
|------|----------|------|
| opencv-python | >= 4.5.0 | 图像处理 |
| numpy | >= 1.20.0 | 数值计算 |
| matplotlib | >= 3.3.0 | 数据可视化 |
| scipy | >= 1.6.0 | 信号处理、插值 |

### 2.2 完整依赖列表

```
opencv-python>=4.5.0
numpy>=1.20.0
matplotlib>=3.3.0
scipy>=1.6.0
```

## 3. 安装步骤

### 3.1 Windows环境

#### 步骤1: 安装Python

1. 访问 [Python官网](https://www.python.org/downloads/) 下载Python 3.10+
2. 运行安装程序，勾选 "Add Python to PATH"
3. 验证安装：
   ```cmd
   python --version
   ```

#### 步骤2: 创建虚拟环境

```cmd
# 进入项目目录
cd d:\temp\py_cureve_extractor

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate
```

#### 步骤3: 安装依赖

```cmd
# 升级pip
python -m pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

#### 步骤4: 验证安装

```cmd
python -c "import cv2; import numpy; import matplotlib; import scipy; print('All dependencies installed successfully!')"
```

### 3.2 Linux环境

#### 步骤1: 安装Python

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip

# CentOS/RHEL
sudo yum install python3.10 python3.10-pip
```

#### 步骤2: 创建虚拟环境

```bash
# 进入项目目录
cd /path/to/py_cureve_extractor

# 创建虚拟环境
python3.10 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

#### 步骤3: 安装依赖

```bash
# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

#### 步骤4: 验证安装

```bash
python -c "import cv2; import numpy; import matplotlib; import scipy; print('All dependencies installed successfully!')"
```

### 3.3 macOS环境

#### 步骤1: 安装Python

```bash
# 使用Homebrew安装
brew install python@3.10
```

#### 步骤2: 创建虚拟环境

```bash
# 进入项目目录
cd /path/to/py_cureve_extractor

# 创建虚拟环境
python3.10 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

#### 步骤3: 安装依赖

```bash
# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

## 4. 可选配置

### 4.1 配置pip镜像源（国内用户推荐）

#### Windows

创建或编辑 `%APPDATA%\pip\pip.ini`:

```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
```

#### Linux/macOS

创建或编辑 `~/.pip/pip.conf`:

```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
```

### 4.2 配置Matplotlib中文字体

如果需要显示中文标签，配置Matplotlib字体：

```python
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']  # Windows
# plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']  # Linux
plt.rcParams['axes.unicode_minus'] = False
```

## 5. 开发环境配置

### 5.1 安装开发工具

```bash
# 安装代码格式化工具
pip install black flake8

# 安装类型检查工具
pip install mypy

# 安装测试工具
pip install pytest
```

### 5.2 配置VS Code

创建 `.vscode/settings.json`:

```json
{
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true
}
```

## 6. 常见安装问题

### 6.1 OpenCV安装失败

**问题**: `pip install opencv-python` 失败

**解决方案**:
```bash
# 尝试安装opencv-python-headless
pip install opencv-python-headless

# 或使用conda
conda install -c conda-forge opencv
```

### 6.2 NumPy版本冲突

**问题**: NumPy版本与其他库不兼容

**解决方案**:
```bash
# 卸载所有相关库
pip uninstall numpy opencv-python matplotlib scipy -y

# 按顺序重新安装
pip install numpy
pip install opencv-python
pip install matplotlib
pip install scipy
```

### 6.3 权限问题（Linux/macOS）

**问题**: `Permission denied`

**解决方案**:
```bash
# 使用用户级安装
pip install --user -r requirements.txt

# 或使用sudo（不推荐）
sudo pip install -r requirements.txt
```

## 7. 环境验证

### 7.1 运行测试脚本

```bash
# 运行基本测试
python curve_extractor.py test/fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 4 --ystep 1 --samples 100
```

### 7.2 检查输出

确认以下文件已生成：
- `test/fig1_extraction_vis.png`
- `test/fig1_reproduced.png`
- `test/fig1.dat`
- `test/fig1_report.txt`

## 8. 环境卸载

```bash
# 退出虚拟环境
deactivate

# 删除虚拟环境目录
# Windows:
rmdir /s venv
# Linux/macOS:
rm -rf venv
```
