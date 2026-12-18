# -*- coding: utf-8 -*-
# 坐标 / 几何工具函数（原 ZeProjectileScript/config.py 的公共函数，移植到 Public 共用）
import math


def line_points(point1, point2):
    """
    计算两点之间的所有整数坐标（Bresenham直线算法）
    """
    points = []

    x1, y1, z1 = point1
    x2, y2, z2 = point2

    # 计算差值
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    dz = abs(z2 - z1)

    # 确定步进方向
    xs = 1 if x2 > x1 else -1
    ys = 1 if y2 > y1 else -1
    zs = 1 if z2 > z1 else -1

    # 判断主导轴
    if dx >= dy and dx >= dz:
        p1 = 2 * dy - dx
        p2 = 2 * dz - dx
        x, y, z = x1, y1, z1
        while x != x2:
            points.append((x, y, z))
            x += xs
            if p1 >= 0:
                y += ys
                p1 -= 2 * dx
            p1 += 2 * dy
            if p2 >= 0:
                z += zs
                p2 -= 2 * dx
            p2 += 2 * dz
    elif dy >= dx and dy >= dz:
        p1 = 2 * dx - dy
        p2 = 2 * dz - dy
        x, y, z = x1, y1, z1
        while y != y2:
            points.append((x, y, z))
            y += ys
            if p1 >= 0:
                x += xs
                p1 -= 2 * dy
            p1 += 2 * dx
            if p2 >= 0:
                z += zs
                p2 -= 2 * dy
            p2 += 2 * dz
    else:
        p1 = 2 * dx - dz
        p2 = 2 * dy - dz
        x, y, z = x1, y1, z1
        while z != z2:
            points.append((x, y, z))
            z += zs
            if p1 >= 0:
                x += xs
                p1 -= 2 * dz
            p1 += 2 * dx
            if p2 >= 0:
                y += ys
                p2 -= 2 * dz
            p2 += 2 * dy

    # 添加终点
    points.append((x2, y2, z2))

    return points


def round_coordinate(point):
    """
    将浮点坐标四舍五入为整数坐标
    """
    x, y, z = point
    return (int(round(x)), int(round(y)), int(round(z)))


def compare_coordinates(point1, point2, tolerance=0):
    """
    比较两个坐标的直线距离是否在指定误差范围内
    """
    x1, y1, z1 = point1
    x2, y2, z2 = point2

    distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)

    return distance <= tolerance


def distance_between(point1, point2):
    """
    计算两点之间的直线距离
    """
    x1, y1, z1 = point1
    x2, y2, z2 = point2

    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)


def add_pos(point, x=0, y=0, z=0):
    """
    对坐标的某个值做加减
    """
    x1, y1, z1 = point
    return (x1 + x, y1 + y, z1 + z)


def perpendicular_distance(point, line_start, line_end):
    """
    计算点到线段的垂线长度（最短距离）
    """
    x0, y0, z0 = point
    x1, y1, z1 = line_start
    x2, y2, z2 = line_end

    # 计算直线的方向向量
    dx = x2 - x1
    dy = y2 - y1
    dz = z2 - z1

    # 计算直线长度的平方
    line_length_sq = dx * dx + dy * dy + dz * dz

    # 如果起点和终点重合，返回点到起点的距离
    if line_length_sq == 0:
        return math.sqrt((x0 - x1) ** 2 + (y0 - y1) ** 2 + (z0 - z1) ** 2)

    # 计算投影参数 t
    t = ((x0 - x1) * dx + (y0 - y1) * dy + (z0 - z1) * dz) / line_length_sq

    # 如果投影点在线段外，则计算到最近端点的距离
    if t < 0:
        return math.sqrt((x0 - x1) ** 2 + (y0 - y1) ** 2 + (z0 - z1) ** 2)
    elif t > 1:
        return math.sqrt((x0 - x2) ** 2 + (y0 - y2) ** 2 + (z0 - z2) ** 2)

    # 计算投影点坐标
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    proj_z = z1 + t * dz

    # 返回点到投影点的距离
    return math.sqrt((x0 - proj_x) ** 2 + (y0 - proj_y) ** 2 + (z0 - proj_z) ** 2)
