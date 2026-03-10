# 曲线提取器 (Curve Extractor)

**版本**: v1.0.0  
**许可证**: MIT License  
**作者**: Curve Extractor Team

---

## 项目简介

曲线提取器是一个基于Python的图像曲线数据提取工具，能够从科学论文、技术报告等图像中自动识别并提取曲线数据。该工具支持多种颜色曲线的识别，可将像素坐标转换为实际数据坐标，并导出为Tecplot等标准数据格式。

## 核心功能

- **红色矩形框检测**: 自动识别图像中的红色坐标轴边框，精确定位绘图区域
- **多颜色曲线提取**: 支持红、蓝、绿、黄、青、品红、橙、紫、黑等9种颜色的曲线识别
- **黑色曲线检测**: 使用RGB颜色空间检测黑色/深灰色曲线，支持虚线检测
- **坐标映射**: 根据用户提供的坐标轴范围，将像素坐标精确转换为数据坐标
- **自适应采样**: 根据曲线变化程度智能调整采样密度
- **数据导出**: 支持Tecplot数据格式导出
- **可视化验证**: 生成提取可视化图和复现图像，便于验证提取效果

## 快速开始

### 环境要求

- Python 3.8+
- OpenCV 4.x
- NumPy
- Matplotlib
- SciPy

### 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 基本用法

```bash
python curve_extractor.py <图像文件> \
    --xmin <X最小值> --xmax <X最大值> --xstep <X步长> \
    --ymin <Y最小值> --ymax <Y最大值> --ystep <Y步长> \
    [--samples <采样点数>] [--adaptive]
```

### 示例

```bash
# 基本用法
python curve_extractor.py fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 4 --ystep 1

# 使用自适应采样
python curve_extractor.py fig2.png --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500 --adaptive
```

## 输出文件

处理完成后，将生成以下文件：

| 文件名 | 说明 |
|--------|------|
| `*_extraction_vis.png` | 提取可视化图，显示检测到的曲线点 |
| `*_reproduced.png` | 复现图像，使用提取数据重新绘制的曲线 |
| `*.dat` | Tecplot格式数据文件 |
| `*_report.txt` | 验证报告，包含坐标转换精度等信息 |

## 项目结构

```
py_cureve_extractor/
├── curve_extractor.py      # 主脚本
├── requirements.txt        # 依赖列表
├── run_batch.bat          # Windows批处理脚本
├── run_batch.sh           # Linux批处理脚本
├── test/                  # 测试图像目录
│   ├── fig1.png
│   ├── fig2.png
│   └── ...
├── docs/                  # 技术文档目录
│   ├── README.md          # 项目概述（本文件）
│   ├── architecture.md    # 架构设计
│   ├── algorithms.md      # 算法及理论
│   ├── installation.md    # 环境配置指南
│   ├── usage.md           # 使用方法
│   ├── api.md             # API接口文档
│   ├── deployment.md      # 部署流程
│   ├── faq.md             # 常见问题解决方案
│   ├── changelog.md       # 版本历史记录
│   └── roadmap.md         # 改进方向
└── .gitignore             # Git忽略文件配置
```

## 文档导航

- [架构设计](architecture.md) - 了解项目的整体架构设计
- [算法及理论](algorithms.md) - 深入了解核心算法原理
- [环境配置指南](installation.md) - 详细的安装配置说明
- [使用方法](usage.md) - 完整的使用教程和示例
- [API接口文档](api.md) - 详细的API参考文档
- [部署流程](deployment.md) - 生产环境部署指南
- [常见问题](faq.md) - 问题排查和解决方案
- [版本历史](changelog.md) - 版本更新记录
- [改进方向](roadmap.md) - 未来开发计划

## 技术支持

如遇到问题，请查阅[常见问题解决方案](faq.md)或提交Issue。

## 许可证

本项目采用 MIT License 许可证。
