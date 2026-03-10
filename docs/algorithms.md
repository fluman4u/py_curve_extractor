# 算法及理论

## 1. 概述

本文档详细介绍曲线提取器中使用的核心算法和理论基础。

## 2. 红色矩形框检测算法

### 2.1 算法目标

自动检测图像中标记绘图区域的红色矩形框，确定绘图区域的像素边界。

### 2.2 算法流程

```
输入: BGR图像
    │
    ▼
┌─────────────────┐
│ HSV颜色空间转换 │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ 红色区域分割    │  H∈[0,10]∪[160,180], S>100, V>100
└─────────────────┘
    │
    ├──────────────────────┐
    ▼                      ▼
┌─────────────────┐  ┌─────────────────┐
│ 方法1: 霍夫变换 │  │ 方法2: 轮廓检测 │
│ (优先)          │  │ (备用)          │
└─────────────────┘  └─────────────────┘
    │                      │
    └──────────┬───────────┘
               ▼
       ┌─────────────────┐
       │ 确定边界坐标    │
       └─────────────────┘
               │
               ▼
输出: plot_left, plot_right, plot_top, plot_bottom
```

### 2.3 霍夫变换检测直线

**理论基础**: 霍夫变换将图像空间中的直线映射到参数空间中的点。

**实现步骤**:
1. Canny边缘检测
2. 霍夫变换检测直线段
3. 分离水平线和垂直线（根据角度阈值±10°）
4. 选择最外侧的水平和垂直线

```python
edges = cv2.Canny(red_mask, 50, 150, apertureSize=3)
lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, 
                        minLineLength=min(width, height)//5, maxLineGap=10)
```

### 2.4 轮廓检测（备用方案）

**理论基础**: 查找二值图像中的连通区域边界。

**实现步骤**:
1. 形态学闭操作和开操作增强红色区域
2. 查找所有外部轮廓
3. 选择面积最大的轮廓
4. 获取边界矩形

## 3. 颜色分割算法

### 3.1 HSV颜色空间

**理论基础**: HSV（Hue, Saturation, Value）颜色空间将颜色信息与亮度信息分离，更适合颜色分割。

**HSV颜色模型**:
- **H (Hue)**: 色调，0-180°，表示颜色类型
- **S (Saturation)**: 饱和度，0-255，表示颜色纯度
- **V (Value)**: 明度，0-255，表示颜色亮度

### 3.2 颜色范围定义

| 颜色 | H范围 | S范围 | V范围 |
|------|-------|-------|-------|
| 红色 | [0,10]∪[160,180] | [120, 255] | [100, 255] |
| 蓝色 | [100, 130] | [120, 255] | [100, 255] |
| 绿色 | [45, 75] | [100, 255] | [80, 255] |
| 黄色 | [20, 35] | [120, 255] | [100, 255] |
| 青色 | [85, 100] | [120, 255] | [100, 255] |
| 品红 | [140, 170] | [120, 255] | [100, 255] |
| 橙色 | [10, 20] | [120, 255] | [100, 255] |
| 紫色 | [135, 155] | [100, 255] | [100, 255] |

### 3.3 黑色曲线检测

**理论基础**: 黑色在HSV空间中难以定义（低S、低V），因此使用RGB灰度空间检测。

**实现方法**:
```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
black_mask = cv2.inRange(gray, 0, 180)  # 灰度值低于180
```

**排除其他颜色**:
```python
# 创建其他颜色掩码并膨胀
other_colors_mask = cv2.dilate(other_colors_mask, kernel, iterations=3)
# 排除其他颜色区域
black_mask = cv2.bitwise_and(black_mask, cv2.bitwise_not(other_colors_mask))
```

## 4. 形态学操作

### 4.1 开操作 (Morphological Opening)

**定义**: 先腐蚀后膨胀

**作用**: 去除小的噪声点，保持大区域形状

```python
kernel = np.ones((2, 2), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
```

### 4.2 闭操作 (Morphological Closing)

**定义**: 先膨胀后腐蚀

**作用**: 填充小孔洞，连接断开的区域

```python
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
```

### 4.3 虚线连接

**问题**: 虚线曲线在分割后呈断续的点段

**解决方案**: 使用水平方向的核进行闭操作

```python
kernel_dashed = np.ones((1, 15), np.uint8)  # 水平方向核
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_dashed)
```

## 5. 坐标映射算法

### 5.1 线性映射模型

**理论基础**: 假设像素坐标与数据坐标呈线性关系。

**映射公式**:

对于X轴：
```
x_data = x_min + (px - plot_left) / (plot_right - plot_left) × (x_max - x_min)
```

对于Y轴（注意Y轴方向相反）：
```
y_data = y_min + (plot_bottom - py) / (plot_bottom - plot_top) × (y_max - y_min)
```

### 5.2 坐标系转换图示

```
像素坐标系:                    数据坐标系:
(0,0) ──────────────▶         y_max ──────────────▶
  │                              │
  │    plot_left    plot_right   │    x_min       x_max
  │        │            │        │        │         │
  │        ┌────────────┐        │        ┌─────────┐
  │        │            │        │        │         │
  │        │  绘图区域  │        │        │ 绘图区域│
  │        │            │        │        │         │
  │        └────────────┘        │        └─────────┘
  │   plot_top                  │    y_min
  │   plot_bottom               │
  ▼                              ▼
```

## 6. 曲线平滑算法

### 6.1 Savitzky-Golay滤波器

**理论基础**: Savitzky-Golay滤波器通过局部多项式最小二乘拟合来平滑数据，同时保持曲线的形状特征。

**优点**:
- 保持曲线的峰值和谷值
- 不引入相位偏移
- 适用于非周期性数据

**实现**:
```python
from scipy.signal import savgol_filter
y_smooth = savgol_filter(y_arr, window_size, poly_order)
```

**参数选择**:
- `window_size`: 窗口大小，通常取奇数（5, 7, 9...）
- `poly_order`: 多项式阶数，通常取2或3

## 7. 自适应采样算法

### 7.1 算法原理

**目标**: 在曲线变化剧烈的区域增加采样密度，在平缓区域减少采样密度。

**理论基础**: 基于曲线的一阶导数（变化率）和二阶导数（曲率）分配采样权重。

### 7.2 权重计算

```python
# 一阶导数（变化率）
dy = np.gradient(y_array, x_array)

# 二阶导数（曲率）
d2y = np.gradient(dy, x_array)

# 归一化
dy_norm = np.abs(dy) / np.max(np.abs(dy))
d2y_norm = np.abs(d2y) / np.max(np.abs(d2y))

# 综合权重
weights = 0.5 * dy_norm + 0.5 * d2y_norm + 0.3  # 基础权重
```

### 7.3 左侧区域增强

为了提高曲线起始区域的精度，对左侧区域增加权重：

```python
# 左侧20%区域权重增加5倍
left_threshold_20 = x_array[0] + x_range * 0.2
weights = np.where(x_array <= left_threshold_20, weights * 5.0, weights)

# 左侧10%区域权重再增加3倍
left_threshold_10 = x_array[0] + x_range * 0.1
weights = np.where(x_array <= left_threshold_10, weights * 3.0, weights)
```

### 7.4 采样点生成

```python
# 计算累积分布
cumsum_weights = np.cumsum(weights)
cumsum_weights = cumsum_weights / cumsum_weights[-1]

# 在累积分布上均匀采样
uniform_samples = np.linspace(0, 1, num_samples)
x_new = np.interp(uniform_samples, cumsum_weights, x_array)
```

## 8. 虚线插值算法

### 8.1 虚线检测

**特征**: 虚线的X坐标存在大的空缺（gap）

**检测方法**:
```python
gaps = [x_coords[i] - x_coords[i-1] for i in range(1, len(x_coords))]
max_gap = max(gaps)
avg_gap = sum(gaps) / len(gaps)

# 如果最大空缺大于平均空缺的3倍，认为是虚线
if max_gap > avg_gap * 3:
    is_dashed = True
```

### 8.2 线性插值

```python
x_new = np.arange(x_min, x_max + 1, 1)
y_new = np.interp(x_new, x_coords, y_coords)
```

## 9. 连通区域分析

### 9.1 算法原理

**理论基础**: 连通区域标记算法将二值图像中的连通区域分配唯一标签。

**实现**:
```python
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
```

### 9.2 过滤准则

| 特征 | 条件 | 说明 |
|------|------|------|
| 面积 | > max_area × 5% | 过滤小噪声区域 |
| 宽高比 | > 1.5 | 曲线水平延伸，宽高比大 |

## 10. 误差分析

### 10.1 坐标转换误差

**来源**:
1. 红框检测精度（像素级）
2. 图像分辨率
3. 曲线绘制精度

**误差估计**:
- 绝对误差: 通常 < 0.01 × 数据范围
- 相对误差: 通常 < 1%

### 10.2 曲线提取误差

**来源**:
1. 颜色分割精度
2. 抗锯齿处理
3. 曲线重叠

**改进方向**:
- 提高颜色分割精度
- 使用亚像素级定位
- 多通道分离
