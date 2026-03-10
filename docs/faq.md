# 常见问题解决方案

## 1. 安装问题

### 1.1 pip安装失败

**问题描述**:
```
pip install -r requirements.txt
ERROR: Could not find a version that satisfies the requirement...
```

**解决方案**:

```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 1.2 OpenCV安装失败

**问题描述**:
```
ERROR: Failed building wheel for opencv-python
```

**解决方案**:

```bash
# 尝试安装headless版本
pip install opencv-python-headless

# 或使用conda
conda install -c conda-forge opencv
```

### 1.3 权限错误

**问题描述**:
```
PermissionError: [Errno 13] Permission denied
```

**解决方案**:

```bash
# 使用虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 或使用用户级安装
pip install --user -r requirements.txt
```

## 2. 运行问题

### 2.1 图像加载失败

**问题描述**:
```
ValueError: 无法加载图像: xxx.png
```

**解决方案**:

1. 检查文件路径是否正确
2. 检查文件格式是否支持（PNG, JPG, BMP）
3. 检查文件是否损坏

```bash
# 验证文件存在
ls -la xxx.png

# 验证文件格式
file xxx.png
```

### 2.2 未检测到红色矩形框

**问题描述**:
```
未检测到红色矩形框，使用默认边界
```

**解决方案**:

1. 确认图像中有红色矩形框
2. 检查红色框颜色是否标准（纯红色）
3. 如果没有红框，手动确认默认边界是否合适

### 2.3 黑色曲线提取不准确

**问题描述**:
黑色曲线有很多噪声点或漏提取

**解决方案**:

1. 检查原图中黑色曲线的实际颜色
2. 尝试调整黑色阈值（修改代码）
3. 确保曲线与背景有足够对比度

### 2.4 坐标转换误差大

**问题描述**:
```
坐标转换验证失败
最大相对误差: X=5.00%
```

**解决方案**:

1. 核对坐标轴参数是否正确
2. 检查红框检测结果
3. 确保图像没有畸变

## 3. 输出问题

### 3.1 输出文件无法打开

**解决方案**:

1. 检查磁盘空间
2. 检查文件权限
3. 确保处理过程正常完成

### 3.2 复现图像与原图不符

**解决方案**:

1. 检查提取可视化图，确认曲线点是否正确
2. 增加采样点数量
3. 使用自适应采样

```bash
python curve_extractor.py fig.png --samples 500 --adaptive ...
```

## 4. 性能问题

### 4.1 处理速度慢

**解决方案**:

1. 减少采样点数量
2. 使用较小的图像
3. 禁用自适应采样

### 4.2 内存占用高

**解决方案**:

1. 使用较小的图像
2. 增加系统内存
3. 分批处理

## 5. 其他问题

### 5.1 中文路径问题

**问题描述**:
图像路径包含中文时无法加载

**解决方案**:

```python
import cv2
import numpy as np

def imread_chinese(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), -1)

image = imread_chinese("中文路径/图像.png")
```

### 5.2 Matplotlib中文显示问题

**解决方案**:

```python
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei']  # Windows
plt.rcParams['axes.unicode_minus'] = False
```

## 6. 调试技巧

### 6.1 查看中间结果

```python
import cv2
import matplotlib.pyplot as plt

# 查看颜色掩码
plt.imshow(mask, cmap='gray')
plt.show()
```

### 6.2 打印详细信息

```python
# 在关键位置添加打印语句
print(f"检测到 {len(points)} 个点")
print(f"Y范围: {min(y_values):.3f} - {max(y_values):.3f}")
```

## 7. 获取帮助

如果以上解决方案无法解决您的问题，请：

1. 查阅[API文档](api.md)
2. 查看[算法说明](algorithms.md)
3. 提交Issue并附上：
   - 错误信息
   - 输入图像（如果可能）
   - 命令行参数
   - Python版本和操作系统
