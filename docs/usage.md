# 使用方法

## 1. 命令行界面

### 1.1 基本语法

```bash
python curve_extractor.py <图像文件> [参数]
```

### 1.2 必需参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `image` | 文件路径 | 输入图像文件路径 |
| `--xmin` | 浮点数 | X轴最小值 |
| `--xmax` | 浮点数 | X轴最大值 |
| `--xstep` | 浮点数 | X轴刻度步长 |
| `--ymin` | 浮点数 | Y轴最小值 |
| `--ymax` | 浮点数 | Y轴最大值 |
| `--ystep` | 浮点数 | Y轴刻度步长 |

### 1.3 可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--samples` | 整数 | 100 | 采样点数量 |
| `--adaptive` | 标志 | False | 启用自适应采样 |

### 1.4 帮助信息

```bash
python curve_extractor.py --help
```

## 2. 使用示例

### 2.1 基本用法

```bash
python curve_extractor.py fig1.png \
    --xmin 4 --xmax 5 --xstep 0.25 \
    --ymin -1 --ymax 4 --ystep 1
```

### 2.2 自定义采样点数

```bash
python curve_extractor.py fig2.png \
    --xmin 0 --xmax 720 --xstep 90 \
    --ymin 0 --ymax 2 --ystep 0.2 \
    --samples 500
```

### 2.3 使用自适应采样

```bash
python curve_extractor.py fig3.png \
    --xmin 0 --xmax 1 --xstep 0.25 \
    --ymin -4 --ymax 8 --ystep 2 \
    --samples 500 --adaptive
```

### 2.4 处理test目录下的图像

```bash
python curve_extractor.py test/fig1.png \
    --xmin 4 --xmax 5 --xstep 0.25 \
    --ymin -1 --ymax 4 --ystep 1 \
    --samples 200
```

## 3. 批量处理

### 3.1 Windows批处理

运行 `run_batch.bat`:

```cmd
.\run_batch.bat
```

批处理文件内容示例：

```batch
@echo off
call venv\Scripts\activate.bat

python curve_extractor.py test\fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 4 --ystep 1 --samples 200
python curve_extractor.py test\fig2.png --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500 --adaptive

deactivate
pause
```

### 3.2 Linux/macOS批处理

运行 `run_batch.sh`:

```bash
chmod +x run_batch.sh
./run_batch.sh
```

批处理文件内容示例：

```bash
#!/bin/bash
source venv/bin/activate

python curve_extractor.py test/fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 4 --ystep 1 --samples 200
python curve_extractor.py test/fig2.png --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500 --adaptive

deactivate
```

## 4. 输出文件说明

### 4.1 文件列表

处理完成后，在输入图像同目录下生成以下文件：

| 文件名 | 格式 | 说明 |
|--------|------|------|
| `*_extraction_vis.png` | PNG | 提取可视化图 |
| `*_reproduced.png` | PNG | 复现图像 |
| `*.dat` | 文本 | Tecplot数据文件 |
| `*_report.txt` | 文本 | 验证报告 |

### 4.2 提取可视化图

显示原始图像上检测到的曲线点位置：
- 绿色矩形框：检测到的绘图区域边界
- 彩色圆圈：检测到的曲线点（与曲线同色）

### 4.3 复现图像

使用提取的数据重新绘制的曲线图：
- 坐标轴范围与原图一致
- 曲线颜色与原图一致
- 可用于验证提取效果

### 4.4 Tecplot数据文件

标准Tecplot格式，可直接导入Tecplot等后处理软件：

```
TITLE = "Curve Data from fig1.png"
VARIABLES = "X" "Y"
ZONE T="red", I=100, F=POINT
4.123456 1.234567
4.234567 1.345678
...
ZONE T="blue", I=100, F=POINT
...
```

### 4.5 验证报告

包含以下信息：
- 坐标轴范围和刻度
- 绘图区域像素坐标
- 坐标转换误差
- 提取的曲线统计信息

## 5. 参数选择指南

### 5.1 如何确定坐标轴范围

1. **查看原图**: 观察图像中坐标轴的刻度值
2. **确定范围**: 记录X轴和Y轴的最小值、最大值
3. **确定步长**: 观察刻度线之间的间隔

**示例**:
- X轴刻度: 4, 4.25, 4.5, 4.75, 5 → `--xmin 4 --xmax 5 --xstep 0.25`
- Y轴刻度: -1, 0, 1, 2, 3, 4 → `--ymin -1 --ymax 4 --ystep 1`

### 5.2 采样点数选择

| 场景 | 推荐值 | 说明 |
|------|--------|------|
| 快速预览 | 50-100 | 快速处理，适合初步验证 |
| 常规使用 | 200-500 | 平衡精度和速度 |
| 高精度需求 | 500-1000 | 高精度提取，适合后续分析 |

### 5.3 何时使用自适应采样

**推荐使用**:
- 曲线变化不均匀
- 曲线起始区域重要
- 曲线有陡峭变化

**不推荐使用**:
- 曲线变化均匀
- 需要均匀采样点

## 6. 支持的曲线颜色

| 颜色 | 英文名 | 说明 |
|------|--------|------|
| 红色 | red | 包括深红、浅红 |
| 蓝色 | blue | 包括深蓝、浅蓝 |
| 绿色 | green | 包括深绿、浅绿 |
| 黄色 | yellow | 包括深黄、浅黄 |
| 青色 | cyan | 青色曲线 |
| 品红 | magenta | 品红色曲线 |
| 橙色 | orange | 橙色曲线 |
| 紫色 | purple | 紫色曲线 |
| 黑色 | black | 黑色/深灰色曲线（包括虚线） |

## 7. 处理流程详解

### 7.1 步骤概览

```
1. 加载图像
   └── 读取图像文件，转换为BGR、灰度、HSV格式

2. 检测红色矩形框
   └── 确定绘图区域的像素边界

3. 验证坐标转换
   └── 检查坐标映射的准确性

4. 提取曲线
   └── 基于颜色分割提取各颜色曲线

5. 生成可视化图
   └── 在原图上标注检测到的曲线点

6. 生成复现图像
   └── 使用提取数据重新绘制曲线

7. 导出数据
   └── 保存为Tecplot格式

8. 生成报告
   └── 输出验证报告
```

### 7.2 控制台输出示例

```
✓ 图像尺寸: 800 x 600

【步骤1】检测红色矩形框...
  检测到红色矩形框边线中心:
    上边界 y=50
    下边界 y=550
    左边界 x=100
    右边界 x=700
  绘图区域: 左=100, 右=700, 上=50, 下=550

【步骤3】验证坐标转换准确性...
  像素(100, 50) -> 数据(4.0000, 4.0000), 期望(4.0000, 4.0000), 误差(0.0000, 0.0000)
  ...
  ✓ 坐标转换验证通过

【步骤2】提取曲线...
  ✓ 找到 red      曲线:  500 个点
  ✓ 找到 blue     曲线:  480 个点
  共提取 2 条曲线

【步骤4】生成提取可视化图...
  ✓ 可视化图已保存: fig1_extraction_vis.png

【步骤5】生成复现图像...
  ✓ 复现图像已保存: fig1_reproduced.png

【步骤6】导出Tecplot数据文件...
  ✓ 数据文件已保存: fig1.dat
    包含 2 条曲线

【步骤7】生成验证报告...
  ✓ 验证报告已保存: fig1_report.txt

============================================================
处理完成!
============================================================
```

## 8. 注意事项

### 8.1 图像要求

- 图像格式: PNG, JPG, BMP等常见格式
- 图像质量: 清晰、无模糊
- 坐标轴: 建议有红色矩形框标记

### 8.2 常见问题

1. **未检测到红框**: 使用默认边界（距边缘50像素）
2. **曲线提取不完整**: 检查颜色是否在支持列表中
3. **坐标转换误差大**: 确认坐标轴参数正确

### 8.3 最佳实践

1. 使用高分辨率图像
2. 确保曲线颜色与背景有明显对比
3. 准确提供坐标轴范围参数
4. 先用少量采样点测试，确认效果后增加采样点
