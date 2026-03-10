# API接口文档

## 1. 概述

曲线提取器提供面向对象的API接口，核心类为`CurveExtractor`。本文档详细描述所有公共方法和属性。

## 2. CurveExtractor 类

### 2.1 类定义

```python
class CurveExtractor:
    """曲线提取器类 - v1.0.0"""
```

### 2.2 构造函数

```python
def __init__(
    self,
    image_path: str,
    x_min: float,
    x_max: float,
    x_step: float,
    y_min: float,
    y_max: float,
    y_step: float,
    num_samples: int = 100,
    adaptive_sampling: bool = False
)
```

**参数**:

| 参数名 | 类型 | 必需 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `image_path` | str | 是 | - | 图像文件路径 |
| `x_min` | float | 是 | - | X轴最小值 |
| `x_max` | float | 是 | - | X轴最大值 |
| `x_step` | float | 是 | - | X轴刻度步长 |
| `y_min` | float | 是 | - | Y轴最小值 |
| `y_max` | float | 是 | - | Y轴最大值 |
| `y_step` | float | 是 | - | Y轴刻度步长 |
| `num_samples` | int | 否 | 100 | 采样点数量 |
| `adaptive_sampling` | bool | 否 | False | 是否使用自适应采样 |

**示例**:

```python
extractor = CurveExtractor(
    image_path="fig1.png",
    x_min=4, x_max=5, x_step=0.25,
    y_min=-1, y_max=4, y_step=1,
    num_samples=200,
    adaptive_sampling=True
)
```

### 2.3 类属性

#### 图像数据属性

| 属性名 | 类型 | 说明 |
|--------|------|------|
| `image_path` | str | 图像文件路径 |
| `original_image` | np.ndarray | 原始BGR图像 |
| `gray_image` | np.ndarray | 灰度图像 |
| `hsv_image` | np.ndarray | HSV颜色空间图像 |
| `width` | int | 图像宽度（像素） |
| `height` | int | 图像高度（像素） |

#### 绘图区域属性

| 属性名 | 类型 | 说明 |
|--------|------|------|
| `plot_left` | int | 绘图区域左边界（像素） |
| `plot_right` | int | 绘图区域右边界（像素） |
| `plot_top` | int | 绘图区域上边界（像素） |
| `plot_bottom` | int | 绘图区域下边界（像素） |

#### 坐标轴属性

| 属性名 | 类型 | 说明 |
|--------|------|------|
| `x_min` | float | X轴最小值 |
| `x_max` | float | X轴最大值 |
| `x_step` | float | X轴刻度步长 |
| `x_ticks` | List[float] | X轴刻度值列表 |
| `y_min` | float | Y轴最小值 |
| `y_max` | float | Y轴最大值 |
| `y_step` | float | Y轴刻度步长 |
| `y_ticks` | List[float] | Y轴刻度值列表 |

#### 结果属性

| 属性名 | 类型 | 说明 |
|--------|------|------|
| `curves_raw` | Dict[str, List[Tuple[int, int]]] | 原始像素坐标曲线数据 |
| `curves` | Dict[str, List[Tuple[float, float]]] | 数据坐标曲线数据 |
| `curve_colors` | Dict[str, Tuple[float, float, float]] | 曲线颜色映射（RGB） |
| `validation_results` | Dict | 验证结果 |

## 3. 公共方法

### 3.1 load_image

加载并预处理图像。

```python
def load_image(self) -> None
```

**功能**:
- 读取图像文件
- 转换为灰度图像
- 转换为HSV颜色空间
- 获取图像尺寸

**异常**:
- `ValueError`: 图像文件无法加载

**示例**:

```python
extractor = CurveExtractor(...)
extractor.load_image()
print(f"图像尺寸: {extractor.width} x {extractor.height}")
```

---

### 3.2 detect_red_frame

检测红色矩形框，确定绘图区域边界。

```python
def detect_red_frame(self) -> None
```

**功能**:
- 检测图像中的红色区域
- 使用霍夫变换或轮廓检测确定矩形边界
- 设置`plot_left`, `plot_right`, `plot_top`, `plot_bottom`属性

**示例**:

```python
extractor.load_image()
extractor.detect_red_frame()
print(f"绘图区域: ({extractor.plot_left}, {extractor.plot_top}) - ({extractor.plot_right}, {extractor.plot_bottom})")
```

---

### 3.3 extract_curves_by_color

基于颜色提取曲线。

```python
def extract_curves_by_color(self) -> None
```

**功能**:
- 遍历所有预定义颜色
- 使用颜色分割提取曲线点
- 过滤噪声和误差线
- 转换为数据坐标

**示例**:

```python
extractor.load_image()
extractor.detect_red_frame()
extractor.extract_curves_by_color()
print(f"提取到 {len(extractor.curves)} 条曲线")
for color, points in extractor.curves.items():
    print(f"  {color}: {len(points)} 个点")
```

---

### 3.4 pixel_to_data

将像素坐标转换为数据坐标。

```python
def pixel_to_data(self, px: int, py: int) -> Tuple[float, float]
```

**参数**:
- `px`: X方向像素坐标
- `py`: Y方向像素坐标

**返回值**:
- `Tuple[float, float]`: (x_data, y_data) 数据坐标

**示例**:

```python
x_data, y_data = extractor.pixel_to_data(100, 200)
print(f"像素(100, 200) -> 数据({x_data:.3f}, {y_data:.3f})")
```

---

### 3.5 validate_coordinates

验证坐标转换的准确性。

```python
def validate_coordinates(self) -> bool
```

**返回值**:
- `bool`: 验证是否通过（相对误差 < 1%）

**功能**:
- 检查四个角点的坐标转换精度
- 记录最大误差
- 更新`validation_results`属性

**示例**:

```python
if extractor.validate_coordinates():
    print("坐标转换验证通过")
else:
    print("坐标转换验证失败")
```

---

### 3.6 resample_curve

重采样曲线点。

```python
def resample_curve(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]
```

**参数**:
- `points`: 原始曲线点列表 [(x1, y1), (x2, y2), ...]

**返回值**:
- `List[Tuple[float, float]]`: 重采样后的曲线点列表

**功能**:
- 根据配置选择均匀采样或自适应采样
- 过滤超出范围的异常点
- 使用线性插值

**示例**:

```python
original_points = extractor.curves['red']
resampled_points = extractor.resample_curve(original_points)
print(f"原始点数: {len(original_points)}, 重采样后: {len(resampled_points)}")
```

---

### 3.7 visualize_extraction

生成提取可视化图。

```python
def visualize_extraction(self, output_path: str) -> None
```

**参数**:
- `output_path`: 输出文件路径

**功能**:
- 在原图上绘制绘图区域边界
- 标注检测到的曲线点

**示例**:

```python
extractor.visualize_extraction("output/fig1_extraction_vis.png")
```

---

### 3.8 plot_reproduction

生成复现图像。

```python
def plot_reproduction(self, output_path: str = None) -> None
```

**参数**:
- `output_path`: 输出文件路径（可选）

**功能**:
- 使用提取的数据重新绘制曲线
- 设置与原图一致的坐标轴范围和刻度

**示例**:

```python
extractor.plot_reproduction("output/fig1_reproduced.png")
```

---

### 3.9 export_tecplot

导出为Tecplot格式。

```python
def export_tecplot(self, output_path: str) -> None
```

**参数**:
- `output_path`: 输出文件路径

**功能**:
- 生成标准Tecplot格式数据文件
- 每条曲线作为一个ZONE

**示例**:

```python
extractor.export_tecplot("output/fig1.dat")
```

---

### 3.10 generate_validation_report

生成验证报告。

```python
def generate_validation_report(self, output_path: str) -> None
```

**参数**:
- `output_path`: 输出文件路径

**功能**:
- 生成包含坐标转换精度、曲线统计等信息的报告

**示例**:

```python
extractor.generate_validation_report("output/fig1_report.txt")
```

---

### 3.11 process

执行完整处理流程。

```python
def process(self) -> bool
```

**返回值**:
- `bool`: 处理是否成功

**功能**:
- 按顺序执行所有处理步骤
- 加载图像 → 检测红框 → 验证坐标 → 提取曲线

**示例**:

```python
extractor = CurveExtractor(...)
if extractor.process():
    extractor.visualize_extraction("output/vis.png")
    extractor.plot_reproduction("output/reproduced.png")
    extractor.export_tecplot("output/data.dat")
    extractor.generate_validation_report("output/report.txt")
```

## 4. 私有方法

以下方法为内部使用，不建议直接调用：

| 方法名 | 说明 |
|--------|------|
| `_calculate_ticks` | 计算刻度值列表 |
| `_detect_frame_by_contours` | 通过轮廓检测红框 |
| `_use_default_boundaries` | 使用默认边界 |
| `_filter_noise_regions` | 过滤噪声区域 |
| `_extract_curve_points` | 从掩码提取曲线点 |
| `_interpolate_dashed_line` | 虚线插值 |
| `_adaptive_sample_points` | 自适应采样点计算 |

## 5. 完整使用示例

### 5.1 基本使用

```python
from curve_extractor import CurveExtractor

# 创建提取器实例
extractor = CurveExtractor(
    image_path="test/fig1.png",
    x_min=4, x_max=5, x_step=0.25,
    y_min=-1, y_max=4, y_step=1,
    num_samples=200
)

# 执行处理流程
if extractor.process():
    # 输出结果
    extractor.visualize_extraction("test/fig1_extraction_vis.png")
    extractor.plot_reproduction("test/fig1_reproduced.png")
    extractor.export_tecplot("test/fig1.dat")
    extractor.generate_validation_report("test/fig1_report.txt")
    
    # 访问提取的数据
    for color, points in extractor.curves.items():
        print(f"{color}曲线: {len(points)}个点")
        x_vals = [p[0] for p in points]
        y_vals = [p[1] for p in points]
        print(f"  X范围: [{min(x_vals):.3f}, {max(x_vals):.3f}]")
        print(f"  Y范围: [{min(y_vals):.3f}, {max(y_vals):.3f}]")
```

### 5.2 自定义处理流程

```python
from curve_extractor import CurveExtractor

extractor = CurveExtractor(
    image_path="test/fig2.png",
    x_min=0, x_max=720, x_step=90,
    y_min=0, y_max=2, y_step=0.2,
    num_samples=500,
    adaptive_sampling=True
)

# 分步执行
extractor.load_image()
extractor.detect_red_frame()

# 自定义验证
if not extractor.validate_coordinates():
    print("警告: 坐标转换误差较大")

# 提取曲线
extractor.extract_curves_by_color()

# 自定义数据处理
for color, points in extractor.curves.items():
    # 对每条曲线进行自定义处理
    resampled = extractor.resample_curve(points)
    # ... 自定义处理逻辑 ...

# 输出结果
extractor.visualize_extraction("output/vis.png")
extractor.plot_reproduction("output/reproduced.png")
extractor.export_tecplot("output/data.dat")
```

### 5.3 批量处理

```python
from curve_extractor import CurveExtractor
from pathlib import Path

# 定义处理配置
configs = [
    {
        "image": "test/fig1.png",
        "x_min": 4, "x_max": 5, "x_step": 0.25,
        "y_min": -1, "y_max": 4, "y_step": 1
    },
    {
        "image": "test/fig2.png",
        "x_min": 0, "x_max": 720, "x_step": 90,
        "y_min": 0, "y_max": 2, "y_step": 0.2
    }
]

# 批量处理
for config in configs:
    image_path = config.pop("image")
    extractor = CurveExtractor(image_path, **config)
    
    if extractor.process():
        base_name = Path(image_path).stem
        output_dir = Path(image_path).parent
        
        extractor.visualize_extraction(str(output_dir / f"{base_name}_vis.png"))
        extractor.plot_reproduction(str(output_dir / f"{base_name}_reproduced.png"))
        extractor.export_tecplot(str(output_dir / f"{base_name}.dat"))
        print(f"✓ 处理完成: {image_path}")
    else:
        print(f"✗ 处理失败: {image_path}")
```

## 6. 异常处理

```python
from curve_extractor import CurveExtractor

try:
    extractor = CurveExtractor(
        image_path="nonexistent.png",  # 不存在的文件
        x_min=0, x_max=1, x_step=0.25,
        y_min=0, y_max=1, y_step=0.25
    )
    extractor.load_image()
except ValueError as e:
    print(f"错误: {e}")
except Exception as e:
    print(f"未知错误: {e}")
```
