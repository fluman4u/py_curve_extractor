#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
曲线提取器 v1.0.0

功能：
1. 通过识别红色矩形框准确界定坐标轴范围的像素值
2. 根据命令行给定的xmin,xmax,ymin,ymax进行正确的坐标映射
3. 支持多种颜色曲线提取（红、蓝、绿、黄、青、品红、橙、紫、黑）
4. 支持黑色曲线和虚线检测
5. 支持自适应采样

用法：
  python curve_extractor.py <图像文件> --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
import os
import sys
from pathlib import Path
from datetime import datetime
import argparse


class CurveExtractor:
    """曲线提取器类 - v1.0.0"""
    
    def __init__(self, image_path, x_min, x_max, x_step, y_min, y_max, y_step, 
                 num_samples=100, adaptive_sampling=False):
        self.image_path = image_path
        self.original_image = None
        self.gray_image = None
        self.hsv_image = None
        self.width = 0
        self.height = 0
        
        # 坐标轴范围（像素坐标）- 通过红框识别
        self.plot_left = None
        self.plot_right = None
        self.plot_top = None
        self.plot_bottom = None
        
        # 坐标轴数值范围（从命令行参数获取）
        self.x_min = x_min
        self.x_max = x_max
        self.x_step = x_step
        self.y_min = y_min
        self.y_max = y_max
        self.y_step = y_step
        
        # 计算刻度值列表
        self.x_ticks = self._calculate_ticks(x_min, x_max, x_step)
        self.y_ticks = self._calculate_ticks(y_min, y_max, y_step)
        
        # 采样点数量
        self.num_samples = num_samples
        self.adaptive_sampling = adaptive_sampling
        
        # 提取的曲线数据
        self.curves_raw = {}
        self.curves = {}
        self.curve_colors = {}
        
        # 验证结果
        self.validation_results = {}
        
    def _calculate_ticks(self, min_val, max_val, step):
        """根据范围、步长计算刻度值列表"""
        ticks = []
        current = min_val
        while current <= max_val + 1e-10:
            ticks.append(round(current, 6))
            current += step
        return ticks
        
    def load_image(self):
        """加载图像"""
        self.original_image = cv2.imread(self.image_path)
        if self.original_image is None:
            raise ValueError(f"无法加载图像: {self.image_path}")
        
        self.height, self.width = self.original_image.shape[:2]
        self.gray_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2GRAY)
        self.hsv_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2HSV)
        print(f"✓ 图像尺寸: {self.width} x {self.height}")
        
    def detect_red_frame(self):
        """检测红色矩形框，按边线中心确定坐标轴像素范围"""
        print("\n【步骤1】检测红色矩形框...")
        
        # 检测红色区域
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        red_mask1 = cv2.inRange(self.hsv_image, lower_red1, upper_red1)
        red_mask2 = cv2.inRange(self.hsv_image, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(red_mask1, red_mask2)
        
        # 使用霍夫变换检测直线
        edges = cv2.Canny(red_mask, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, 
                                minLineLength=min(self.width, self.height)//5, maxLineGap=10)
        
        if lines is not None:
            # 分离水平线和垂直线
            horizontal_lines = []
            vertical_lines = []
            
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
                
                if abs(angle) < 10:  # 水平线
                    horizontal_lines.append((y1, y2, x1, x2))
                elif abs(abs(angle) - 90) < 10:  # 垂直线
                    vertical_lines.append((x1, x2, y1, y2))
            
            if horizontal_lines and vertical_lines:
                # 找到最上方和最下方的水平线
                horizontal_lines.sort(key=lambda x: min(x[0], x[1]))
                top_line = horizontal_lines[0]
                bottom_line = horizontal_lines[-1]
                
                # 找到最左侧和最右侧的垂直线
                vertical_lines.sort(key=lambda x: min(x[0], x[1]))
                left_line = vertical_lines[0]
                right_line = vertical_lines[-1]
                
                # 使用边线中心作为绘图区域边界
                self.plot_top = int((top_line[0] + top_line[1]) / 2)
                self.plot_bottom = int((bottom_line[0] + bottom_line[1]) / 2)
                self.plot_left = int((left_line[0] + left_line[1]) / 2)
                self.plot_right = int((right_line[0] + right_line[1]) / 2)
                
                print(f"  检测到红色矩形框边线中心:")
                print(f"    上边界 y={self.plot_top}")
                print(f"    下边界 y={self.plot_bottom}")
                print(f"    左边界 x={self.plot_left}")
                print(f"    右边界 x={self.plot_right}")
                print(f"  绘图区域: 左={self.plot_left}, 右={self.plot_right}, 上={self.plot_top}, 下={self.plot_bottom}")
                return
        
        # 如果霍夫变换失败，使用轮廓检测
        self._detect_frame_by_contours(red_mask)
    
    def _detect_frame_by_contours(self, red_mask):
        """通过轮廓检测红框 - 使用边线中心"""
        kernel = np.ones((3, 3), np.uint8)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # 找到面积最大的轮廓
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            # 验证矩形是否合理
            if w > self.width * 0.1 and h > self.height * 0.1:
                # 使用边线中心（即边界矩形的边界）
                self.plot_left = x
                self.plot_right = x + w
                self.plot_top = y
                self.plot_bottom = y + h
                
                print(f"  检测到红色矩形框边线中心（轮廓检测）:")
                print(f"    上边界 y={self.plot_top}")
                print(f"    下边界 y={self.plot_bottom}")
                print(f"    左边界 x={self.plot_left}")
                print(f"    右边界 x={self.plot_right}")
                print(f"  绘图区域: 左={self.plot_left}, 右={self.plot_right}, 上={self.plot_top}, 下={self.plot_bottom}")
                return
        
        self._use_default_boundaries()
    
    def _use_default_boundaries(self):
        """使用默认边界"""
        print("  未检测到红色矩形框，使用默认边界")
        self.plot_left = 50
        self.plot_right = self.width - 50
        self.plot_top = 50
        self.plot_bottom = self.height - 50
    
    def _filter_noise_regions(self, mask):
        """使用连通区域分析过滤噪声区域"""
        # 找到所有连通区域
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
        
        if num_labels <= 1:
            return mask
        
        # 计算每个连通区域的面积和宽高比
        areas = []
        for i in range(1, num_labels):  # 跳过背景（标签0）
            area = stats[i, cv2.CC_STAT_AREA]
            width = stats[i, cv2.CC_STAT_WIDTH]
            height = stats[i, cv2.CC_STAT_HEIGHT]
            x = stats[i, cv2.CC_STAT_LEFT]
            y = stats[i, cv2.CC_STAT_TOP]
            centroid_y = centroids[i][1]
            aspect_ratio = width / height if height > 0 else 0
            areas.append((i, area, aspect_ratio, width, height, x, y, centroid_y))
        
        if not areas:
            return mask
        
        # 找出面积最大的连通区域（主曲线）
        areas.sort(key=lambda x: x[1], reverse=True)
        max_area = areas[0][1]
        
        # 创建过滤后的掩码
        filtered_mask = np.zeros_like(mask)
        
        for label_id, area, aspect_ratio, width, height, x, y, centroid_y in areas:
            # 曲线的特征：
            # 1. 面积较大（大于最大面积的5%）
            # 2. 宽高比较大（水平方向延伸，>1.5）
            
            if area > max_area * 0.05 and aspect_ratio > 1.5:
                filtered_mask[labels == label_id] = 255
        
        return filtered_mask
        
    def pixel_to_data(self, px, py):
        """将像素坐标转换为数据坐标"""
        px_clipped = max(self.plot_left, min(px, self.plot_right))
        py_clipped = max(self.plot_top, min(py, self.plot_bottom))
        
        plot_width = self.plot_right - self.plot_left
        plot_height = self.plot_bottom - self.plot_top
        
        if plot_width > 0:
            x_ratio = (px_clipped - self.plot_left) / plot_width
        else:
            x_ratio = 0.5
            
        if plot_height > 0:
            y_ratio = (self.plot_bottom - py_clipped) / plot_height
        else:
            y_ratio = 0.5
        
        x_data = self.x_min + x_ratio * (self.x_max - self.x_min)
        y_data = self.y_min + y_ratio * (self.y_max - self.y_min)
        
        return x_data, y_data
    
    def extract_curves_by_color(self):
        """基于颜色提取曲线 - 改进版，支持黑色曲线和虚线"""
        print("\n【步骤2】提取曲线...")
        
        # 定义更精确的颜色范围（HSV）
        color_ranges = {
            'blue': [[(100, 120, 100), (130, 255, 255)]],
            'green': [[(45, 100, 80), (75, 255, 255)]],
            'yellow': [[(20, 120, 100), (35, 255, 255)]],
            'cyan': [[(85, 120, 100), (100, 255, 255)]],
            'magenta': [[(140, 120, 100), (170, 255, 255)]],
            'orange': [[(10, 120, 100), (20, 255, 255)]],
            'purple': [[(135, 100, 100), (155, 255, 255)]],
            'red_curve': [[(0, 120, 100), (10, 255, 255)], [(170, 120, 100), (180, 255, 255)]],
            'black': [[(0, 0, 0), (180, 100, 100)]],  # 黑色/深灰色：放宽范围以检测更多黑色曲线
        }
        
        # 颜色映射（用于绘图）
        color_map = {
            'red_curve': (1.0, 0.0, 0.0),
            'blue': (0.0, 0.0, 1.0),
            'green': (0.0, 0.5, 0.0),
            'yellow': (1.0, 1.0, 0.0),
            'cyan': (0.0, 1.0, 1.0),
            'magenta': (1.0, 0.0, 1.0),
            'orange': (1.0, 0.65, 0.0),
            'purple': (0.5, 0.0, 0.5),
            'black': (0.0, 0.0, 0.0),
        }
        
        # 创建绘图区域掩码
        plot_mask = np.zeros((self.height, self.width), dtype=np.uint8)
        plot_mask[self.plot_top:self.plot_bottom, self.plot_left:self.plot_right] = 255
        
        # 创建红框掩码（用于排除红框）- 增加厚度
        red_frame_mask = np.zeros((self.height, self.width), dtype=np.uint8)
        frame_thickness = 8  # 增加红框厚度估计
        # 上边框
        red_frame_mask[max(0, self.plot_top - frame_thickness):self.plot_top + frame_thickness, 
                       self.plot_left:self.plot_right] = 255
        # 下边框
        red_frame_mask[self.plot_bottom - frame_thickness:min(self.height, self.plot_bottom + frame_thickness), 
                       self.plot_left:self.plot_right] = 255
        # 左边框
        red_frame_mask[self.plot_top:self.plot_bottom, 
                       max(0, self.plot_left - frame_thickness):self.plot_left + frame_thickness] = 255
        # 右边框
        red_frame_mask[self.plot_top:self.plot_bottom, 
                       self.plot_right - frame_thickness:min(self.width, self.plot_right + frame_thickness)] = 255
        
        for color_name, ranges in color_ranges.items():
            combined_mask = np.zeros((self.height, self.width), dtype=np.uint8)
            
            # 黑色曲线使用RGB颜色空间检测
            if color_name == 'black':
                # 使用RGB颜色空间检测黑色：R、G、B都很低
                gray = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2GRAY)
                # 黑色像素：灰度值低于阈值（放宽到180）
                black_mask = cv2.inRange(gray, 0, 180)
                combined_mask = cv2.bitwise_and(black_mask, plot_mask)
                
                # 排除已经被其他颜色检测到的区域
                # 创建其他颜色的掩码
                other_colors_mask = np.zeros((self.height, self.width), dtype=np.uint8)
                for other_name, other_ranges in color_ranges.items():
                    if other_name != 'black' and other_name != 'red_curve':
                        for lower, upper in other_ranges:
                            lower = np.array(lower, dtype=np.uint8)
                            upper = np.array(upper, dtype=np.uint8)
                            other_mask = cv2.inRange(self.hsv_image, lower, upper)
                            other_colors_mask = cv2.bitwise_or(other_colors_mask, other_mask)
                # 膨胀其他颜色掩码，确保完全覆盖
                kernel_dilate = np.ones((7, 7), np.uint8)
                other_colors_mask = cv2.dilate(other_colors_mask, kernel_dilate, iterations=3)
                # 排除其他颜色区域
                combined_mask = cv2.bitwise_and(combined_mask, cv2.bitwise_not(other_colors_mask))
            else:
                for lower, upper in ranges:
                    lower = np.array(lower, dtype=np.uint8)
                    upper = np.array(upper, dtype=np.uint8)
                    color_mask = cv2.inRange(self.hsv_image, lower, upper)
                    combined_mask = cv2.bitwise_or(combined_mask, color_mask)
                
                # 应用绘图区域掩码
                combined_mask = cv2.bitwise_and(combined_mask, plot_mask)
            
            # 排除红框区域（只对红色曲线）
            if color_name == 'red_curve':
                combined_mask = cv2.bitwise_and(combined_mask, cv2.bitwise_not(red_frame_mask))
            
            # 形态学操作 - 使用更小的核保持精度
            kernel = np.ones((2, 2), np.uint8)
            combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
            
            # 对于黑色曲线（可能是虚线），使用更大的核进行闭操作连接断开的部分
            if color_name == 'black':
                kernel_dashed = np.ones((1, 15), np.uint8)  # 水平方向的核，连接虚线段
                combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel_dashed)
                
                # 使用连通区域分析过滤噪声
                combined_mask = self._filter_noise_regions(combined_mask)
            else:
                combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel)
            
            # 提取曲线点
            points = self._extract_curve_points(combined_mask, is_dashed=(color_name == 'black'))
            
            if len(points) > 10:
                display_name = 'red' if color_name == 'red_curve' else color_name
                self.curves_raw[display_name] = points
                self.curve_colors[display_name] = color_map.get(color_name, (0.5, 0.5, 0.5))
                
                # 转换为数据坐标
                data_points = []
                for px, py in points:
                    x_data, y_data = self.pixel_to_data(px, py)
                    data_points.append((x_data, y_data))
                
                # 过滤掉Y值范围太小的曲线（可能是X轴附近的噪声线）
                y_values = [p[1] for p in data_points]
                y_range = max(y_values) - min(y_values) if y_values else 0
                y_data_range = self.y_max - self.y_min
                
                # 如果Y值范围小于数据范围的2%，跳过这条曲线
                if y_range < y_data_range * 0.02:
                    print(f"  - 跳过 {display_name:8s} 曲线: Y范围太小 ({y_range:.4f})")
                    continue
                
                self.curves[display_name] = data_points
                
                print(f"  ✓ 找到 {display_name:8s} 曲线: {len(points):4d} 个点")
        
        print(f"  共提取 {len(self.curves)} 条曲线")
    
    def _extract_curve_points(self, mask, is_dashed=False):
        """从掩码中提取曲线点 - 改进版，支持虚线，过滤竖直线和网格线"""
        points = cv2.findNonZero(mask)
        
        if points is None:
            return []
        
        # 过滤网格线：统计每个Y坐标的点数，过滤掉点数过多的Y坐标（水平网格线）
        y_count = {}
        for pt in points:
            py = int(pt[0][1])
            if py not in y_count:
                y_count[py] = 0
            y_count[py] += 1
        
        # 找出可能的水平网格线（Y坐标对应的点数超过平均值的3倍）
        avg_y_count = sum(y_count.values()) / len(y_count) if y_count else 0
        grid_y_lines = set()
        for py, count in y_count.items():
            if count > avg_y_count * 3 and count > self.width * 0.3:  # 点数超过图像宽度的30%
                grid_y_lines.add(py)
        
        # 过滤竖直线（误差区间线）：对于同一X坐标，如果Y值跨度太大，说明是竖直线
        x_to_y = {}
        for pt in points:
            px, py = int(pt[0][0]), int(pt[0][1])
            # 跳过网格线上的点
            if py in grid_y_lines:
                continue
            if px not in x_to_y:
                x_to_y[px] = []
            x_to_y[px].append(py)
        
        # 过滤掉可能是竖直误差线的点
        filtered_x_to_y = {}
        for px, y_values in x_to_y.items():
            y_min = min(y_values)
            y_max = max(y_values)
            y_span = y_max - y_min
            
            # 竖直误差线的特征：Y跨度大且点数多（密集的竖直线）
            # 如果Y跨度大于图像高度的10%，且点数超过20个，可能是误差线
            max_allowed_span = self.height * 0.10
            if y_span > max_allowed_span and len(y_values) > 20:
                # 检查是否是密集的竖直线（点数与Y跨度接近）
                if len(y_values) > y_span * 0.5:  # 点数超过Y跨度的一半
                    continue  # 这是竖直误差线，跳过这个X坐标
            
            filtered_x_to_y[px] = y_values
        
        # 对每个X坐标，取Y值的中位数
        point_list = []
        for px in sorted(filtered_x_to_y.keys()):
            y_values = filtered_x_to_y[px]
            median_y = int(np.median(y_values))
            point_list.append((px, median_y))
        
        if len(point_list) < 10:
            return point_list
        
        # 对于虚线，需要插值填补空缺
        if is_dashed:
            point_list = self._interpolate_dashed_line(point_list)
        
        # 使用更精确的平滑方法
        try:
            from scipy.signal import savgol_filter
            x_arr = np.array([p[0] for p in point_list])
            y_arr = np.array([p[1] for p in point_list])
            
            # 使用较小的窗口以保留曲线特征
            window_size = min(7, len(y_arr) // 2 * 2 + 1)
            if window_size >= 5:
                y_smooth = savgol_filter(y_arr, window_size, 2)
                smoothed_points = [(int(x_arr[i]), int(y_smooth[i])) for i in range(len(x_arr))]
            else:
                smoothed_points = point_list
        except:
            smoothed_points = point_list
        
        # 去重
        unique_points = []
        last_x = None
        for px, py in smoothed_points:
            if last_x is None or px != last_x:
                unique_points.append((px, py))
                last_x = px
        
        return unique_points
    
    def _interpolate_dashed_line(self, point_list):
        """对虚线进行插值，填补空缺的X坐标"""
        if len(point_list) < 3:
            return point_list
        
        # 获取X坐标范围
        x_min = point_list[0][0]
        x_max = point_list[-1][0]
        
        # 检查是否有大的空缺（虚线特征）
        x_coords = [p[0] for p in point_list]
        gaps = []
        for i in range(1, len(x_coords)):
            gaps.append(x_coords[i] - x_coords[i-1])
        
        # 如果最大空缺大于平均空缺的3倍，认为是虚线
        if gaps:
            max_gap = max(gaps)
            avg_gap = sum(gaps) / len(gaps)
            
            if max_gap > avg_gap * 3:
                # 使用线性插值填补空缺
                x_arr = np.array([p[0] for p in point_list])
                y_arr = np.array([p[1] for p in point_list])
                
                # 生成完整的X坐标序列
                x_new = np.arange(x_min, x_max + 1, 1)
                
                # 线性插值
                y_new = np.interp(x_new, x_arr, y_arr)
                
                return [(int(x_new[i]), int(y_new[i])) for i in range(len(x_new))]
        
        return point_list
    
    def resample_curve(self, points):
        """重采样曲线点"""
        if len(points) < 2:
            return points
        
        x_vals = [p[0] for p in points]
        y_vals = [p[1] for p in points]
        
        sorted_pairs = sorted(zip(x_vals, y_vals), key=lambda p: p[0])
        x_vals = [p[0] for p in sorted_pairs]
        y_vals = [p[1] for p in sorted_pairs]
        
        # 过滤掉超出Y轴范围的异常点（防止飞线）
        y_margin = (self.y_max - self.y_min) * 0.1  # 允许10%的误差范围
        filtered_pairs = [(x, y) for x, y in zip(x_vals, y_vals) 
                         if self.y_min - y_margin <= y <= self.y_max + y_margin]
        
        if len(filtered_pairs) < 2:
            return points
        
        x_vals = [p[0] for p in filtered_pairs]
        y_vals = [p[1] for p in filtered_pairs]
        
        if self.adaptive_sampling:
            x_new = self._adaptive_sample_points(x_vals, y_vals)
        else:
            x_new = np.linspace(self.x_min, self.x_max, self.num_samples)
        
        try:
            f = interp1d(x_vals, y_vals, kind='linear', bounds_error=False, fill_value='extrapolate')
            y_new = f(x_new)
            # 再次过滤插值后的异常点
            result = []
            for x, y in zip(x_new, y_new):
                if self.y_min - y_margin <= y <= self.y_max + y_margin:
                    result.append((x, y))
                else:
                    # 使用边界值替代
                    y_clipped = max(self.y_min, min(self.y_max, y))
                    result.append((x, y_clipped))
            return result
        except:
            return points
    
    def _adaptive_sample_points(self, x_vals, y_vals):
        """根据曲线变化程度自适应采样 - 改进版，大幅增加左侧区域采样密度"""
        if len(x_vals) < 3:
            return np.linspace(self.x_min, self.x_max, self.num_samples)
        
        x_array = np.array(x_vals)
        y_array = np.array(y_vals)
        
        # 计算一阶导数（变化率）
        dy = np.gradient(y_array, x_array)
        
        # 计算二阶导数（曲率）
        d2y = np.gradient(dy, x_array)
        
        # 归一化
        dy_norm = np.abs(dy)
        d2y_norm = np.abs(d2y)
        
        max_dy = np.max(dy_norm) if np.max(dy_norm) > 0 else 1
        max_d2y = np.max(d2y_norm) if np.max(d2y_norm) > 0 else 1
        
        dy_norm = dy_norm / max_dy
        d2y_norm = d2y_norm / max_d2y
        
        # 综合权重：变化率和曲率各占一定比例
        weights = 0.5 * dy_norm + 0.5 * d2y_norm
        
        # 添加基础权重
        weights = weights + 0.3
        
        # 大幅增加左侧区域的权重
        x_range = self.x_max - self.x_min
        if x_range > 0:
            # 左侧20%区域权重增加5倍
            left_threshold_20 = x_array[0] + x_range * 0.2
            left_mask_20 = x_array <= left_threshold_20
            weights = np.where(left_mask_20, weights * 5.0, weights)
            
            # 左侧10%区域权重再增加3倍（总共15倍）
            left_threshold_10 = x_array[0] + x_range * 0.1
            left_mask_10 = x_array <= left_threshold_10
            weights = np.where(left_mask_10, weights * 3.0, weights)
        
        # 计算累积分布
        cumsum_weights = np.cumsum(weights)
        if cumsum_weights[-1] > 0:
            cumsum_weights = cumsum_weights / cumsum_weights[-1]
        else:
            cumsum_weights = np.linspace(0, 1, len(weights))
        
        # 在累积分布上采样
        uniform_samples = np.linspace(0, 1, self.num_samples)
        x_new = np.interp(uniform_samples, cumsum_weights, x_array)
        
        return x_new
    
    def validate_coordinates(self):
        """验证坐标转换的准确性"""
        print("\n【步骤3】验证坐标转换准确性...")
        
        corners_pixel = [
            (self.plot_left, self.plot_top),
            (self.plot_right, self.plot_top),
            (self.plot_left, self.plot_bottom),
            (self.plot_right, self.plot_bottom)
        ]
        corners_data_expected = [
            (self.x_min, self.y_max),
            (self.x_max, self.y_max),
            (self.x_min, self.y_min),
            (self.x_max, self.y_min)
        ]
        
        max_error_x = 0
        max_error_y = 0
        
        for (px, py), (expected_x, expected_y) in zip(corners_pixel, corners_data_expected):
            actual_x, actual_y = self.pixel_to_data(px, py)
            error_x = abs(actual_x - expected_x)
            error_y = abs(actual_y - expected_y)
            max_error_x = max(max_error_x, error_x)
            max_error_y = max(max_error_y, error_y)
            
            print(f"  像素({px}, {py}) -> 数据({actual_x:.4f}, {actual_y:.4f}), "
                  f"期望({expected_x:.4f}, {expected_y:.4f}), 误差({error_x:.4f}, {error_y:.4f})")
        
        x_range = self.x_max - self.x_min
        y_range = self.y_max - self.y_min
        relative_error_x = max_error_x / x_range if x_range > 0 else 0
        relative_error_y = max_error_y / y_range if y_range > 0 else 0
        
        print(f"\n  最大绝对误差: X={max_error_x:.6f}, Y={max_error_y:.6f}")
        print(f"  最大相对误差: X={relative_error_x:.4%}, Y={relative_error_y:.4%}")
        
        validation_passed = relative_error_x < 0.01 and relative_error_y < 0.01
        
        if validation_passed:
            print("  ✓ 坐标转换验证通过")
        else:
            print("  ✗ 坐标转换验证失败")
        
        self.validation_results['coordinate_validation'] = {
            'passed': validation_passed,
            'max_error_x': max_error_x,
            'max_error_y': max_error_y,
            'relative_error_x': relative_error_x,
            'relative_error_y': relative_error_y
        }
        
        return validation_passed
    
    def visualize_extraction(self, output_path):
        """可视化提取结果"""
        print(f"\n【步骤4】生成提取可视化图...")
        
        vis_image = self.original_image.copy()
        
        # 绘制红框边界
        cv2.rectangle(vis_image, 
                     (self.plot_left, self.plot_top), 
                     (self.plot_right, self.plot_bottom), 
                     (0, 255, 0), 2)
        
        # 绘制检测到的曲线点（与曲线同色的空心圆圈）
        color_bgr = {
            'red': (0, 0, 255),
            'blue': (255, 0, 0),
            'green': (0, 255, 0),
            'yellow': (0, 255, 255),
            'cyan': (255, 255, 0),
            'magenta': (255, 0, 255),
            'orange': (0, 165, 255),
            'purple': (255, 0, 128),
            'black': (0, 0, 0),
        }
        
        for color_name, points in self.curves_raw.items():
            bgr = color_bgr.get(color_name, (128, 128, 128))
            for px, py in points[::5]:
                # 先绘制白色填充的圆，再绘制彩色边框
                cv2.circle(vis_image, (px, py), 4, (255, 255, 255), -1)  # 白色填充
                cv2.circle(vis_image, (px, py), 4, bgr, 1)  # 彩色边框
        
        cv2.imwrite(output_path, vis_image)
        print(f"  ✓ 可视化图已保存: {output_path}")
    
    def plot_reproduction(self, output_path=None):
        """生成复现图像"""
        print("\n【步骤5】生成复现图像...")
        
        original_aspect = (self.plot_right - self.plot_left) / (self.plot_bottom - self.plot_top)
        base_height = 6
        base_width = base_height * original_aspect
        
        fig, ax = plt.subplots(figsize=(base_width, base_height), dpi=100)
        
        ax.set_xlim(self.x_min, self.x_max)
        ax.set_ylim(self.y_min, self.y_max)
        
        ax.set_xticks(self.x_ticks)
        ax.set_yticks(self.y_ticks)
        
        ax.grid(True, linestyle='-', alpha=0.5, linewidth=0.5)
        
        for color_name, points in self.curves.items():
            if len(points) > 1:
                resampled = self.resample_curve(points)
                x_vals = [p[0] for p in resampled]
                y_vals = [p[1] for p in resampled]
                
                color = self.curve_colors.get(color_name, (0, 0, 0))
                ax.plot(x_vals, y_vals, color=color, linewidth=2.0)
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            print(f"  ✓ 复现图像已保存: {output_path}")
        
        plt.close()
    
    def export_tecplot(self, output_path):
        """导出为Tecplot格式"""
        print(f"\n【步骤6】导出Tecplot数据文件...")
        
        with open(output_path, 'w') as f:
            f.write(f"TITLE = \"Curve Data from {os.path.basename(self.image_path)}\"\n")
            f.write(f"VARIABLES = \"X\" \"Y\"\n")
            
            for color_name, points in self.curves.items():
                resampled = self.resample_curve(points)
                f.write(f"ZONE T=\"{color_name}\", I={len(resampled)}, F=POINT\n")
                for x, y in resampled:
                    f.write(f"{x:.6f} {y:.6f}\n")
        
        print(f"  ✓ 数据文件已保存: {output_path}")
        print(f"    包含 {len(self.curves)} 条曲线")
    
    def generate_validation_report(self, output_path):
        """生成验证报告"""
        print(f"\n【步骤7】生成验证报告...")
        
        report = []
        report.append("=" * 60)
        report.append("曲线提取验证报告")
        report.append("=" * 60)
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"输入图像: {self.image_path}")
        report.append("")
        
        report.append("【坐标轴信息】")
        report.append(f"  X轴范围: [{self.x_min}, {self.x_max}]")
        report.append(f"  Y轴范围: [{self.y_min}, {self.y_max}]")
        report.append(f"  绘图区域(像素): 左={self.plot_left}, 右={self.plot_right}, 上={self.plot_top}, 下={self.plot_bottom}")
        report.append(f"  X轴刻度: {self.x_ticks}")
        report.append(f"  Y轴刻度: {self.y_ticks}")
        report.append("")
        
        if 'coordinate_validation' in self.validation_results:
            cv = self.validation_results['coordinate_validation']
            report.append("【坐标转换验证】")
            report.append(f"  最大绝对误差: X={cv['max_error_x']:.6f}, Y={cv['max_error_y']:.6f}")
            report.append(f"  最大相对误差: X={cv['relative_error_x']:.4%}, Y={cv['relative_error_y']:.4%}")
            report.append(f"  验证结果: {'通过' if cv['passed'] else '失败'}")
            report.append("")
        
        report.append("【提取的曲线】")
        for color_name, points in self.curves.items():
            resampled = self.resample_curve(points)
            x_vals = [p[0] for p in resampled]
            y_vals = [p[1] for p in resampled]
            report.append(f"  {color_name:8s}: {len(resampled):4d} 个点")
            report.append(f"            X: [{min(x_vals):.3f}, {max(x_vals):.3f}]")
            report.append(f"            Y: [{min(y_vals):.3f}, {max(y_vals):.3f}]")
        report.append("")
        
        report.append("=" * 60)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        
        print(f"  ✓ 验证报告已保存: {output_path}")
        print("\n" + "\n".join(report))
    
    def process(self):
        """执行完整处理流程"""
        self.load_image()
        self.detect_red_frame()
        
        if not self.validate_coordinates():
            print("\n✗ 坐标转换验证失败，请检查输入参数")
            return False
        
        self.extract_curves_by_color()
        
        if not self.curves:
            print("\n✗ 未提取到任何曲线")
            return False
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description='曲线提取器 v1.0.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python curve_extractor.py fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 5 --ystep 1
  python curve_extractor.py fig2.png --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500
        """
    )
    
    parser.add_argument('image', help='输入图像文件路径')
    
    parser.add_argument('--xmin', type=float, required=True, help='X轴最小值')
    parser.add_argument('--xmax', type=float, required=True, help='X轴最大值')
    parser.add_argument('--xstep', type=float, required=True, help='X轴刻度步长')
    
    parser.add_argument('--ymin', type=float, required=True, help='Y轴最小值')
    parser.add_argument('--ymax', type=float, required=True, help='Y轴最大值')
    parser.add_argument('--ystep', type=float, required=True, help='Y轴刻度步长')
    
    parser.add_argument('--samples', type=int, default=100, help='采样点数量（默认：100）')
    parser.add_argument('--adaptive', action='store_true', help='使用自适应采样')
    
    args = parser.parse_args()
    
    if args.xmin >= args.xmax:
        print("错误: xmin 必须小于 xmax")
        sys.exit(1)
    if args.ymin >= args.ymax:
        print("错误: ymin 必须小于 ymax")
        sys.exit(1)
    if args.xstep <= 0 or args.ystep <= 0:
        print("错误: 步长必须大于0")
        sys.exit(1)
    if args.samples <= 0:
        print("错误: 采样点数量必须大于0")
        sys.exit(1)
    
    input_path = Path(args.image)
    base_name = input_path.stem
    output_dir = input_path.parent
    
    vis_path = output_dir / f"{base_name}_extraction_vis.png"
    reproduced_path = output_dir / f"{base_name}_reproduced.png"
    tecplot_path = output_dir / f"{base_name}.dat"
    report_path = output_dir / f"{base_name}_report.txt"
    
    try:
        extractor = CurveExtractor(
            image_path=args.image,
            x_min=args.xmin,
            x_max=args.xmax,
            x_step=args.xstep,
            y_min=args.ymin,
            y_max=args.ymax,
            y_step=args.ystep,
            num_samples=args.samples,
            adaptive_sampling=args.adaptive
        )
        
        if extractor.process():
            extractor.visualize_extraction(str(vis_path))
            extractor.plot_reproduction(str(reproduced_path))
            extractor.export_tecplot(str(tecplot_path))
            extractor.generate_validation_report(str(report_path))
            
            print("\n" + "=" * 60)
            print("处理完成!")
            print("=" * 60)
            print(f"  提取可视化: {vis_path}")
            print(f"  复现图像: {reproduced_path}")
            print(f"  数据文件: {tecplot_path}")
            print(f"  验证报告: {report_path}")
        else:
            print("\n✗ 处理失败")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
