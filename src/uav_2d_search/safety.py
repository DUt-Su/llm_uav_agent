import math
import matplotlib.pyplot as plt


def divide_area(map_width, map_height, num_drones, safe_gap=2):
    """
    沿 x 方向划分搜索区域，并在相邻区域之间设置安全间隔。
    """
    areas = []
    sub_width = map_width / num_drones

    for i in range(num_drones):
        x_min = i * sub_width
        x_max = (i + 1) * sub_width

        if i != 0:
            x_min += safe_gap / 2
        if i != num_drones - 1:
            x_max -= safe_gap / 2

        areas.append({
            "drone_id": f"uav_{i}",
            "x_min": x_min,
            "x_max": x_max,
            "y_min": 0,
            "y_max": map_height
        })

    return areas


def generate_lawnmower_path(area, step):
    """
    在给定子区域内生成弓字形搜索路径。
    """
    path = []
    y = area["y_min"]
    direction = 1

    while y <= area["y_max"]:
        if direction == 1:
            path.append((area["x_min"], y))
            path.append((area["x_max"], y))
        else:
            path.append((area["x_max"], y))
            path.append((area["x_min"], y))

        y += step
        direction *= -1

    # 如果 step 不能刚好到 y_max，补充最后一行，避免顶部漏扫
    if path[-1][1] < area["y_max"]:
        y = area["y_max"]
        if direction == 1:
            path.append((area["x_min"], y))
            path.append((area["x_max"], y))
        else:
            path.append((area["x_max"], y))
            path.append((area["x_min"], y))

    return path


def add_base_to_path(path, base_point):
    """
    将基地起飞点加入路径开头。
    """
    return [base_point] + path


def calculate_path_length(path):
    """
    计算路径总长度。
    """
    length = 0

    for i in range(1, len(path)):
        x1, y1 = path[i - 1]
        x2, y2 = path[i]
        length += math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    return length


def calculate_coverage_rate(areas, map_width, map_height):
    """
    根据实际分配区域面积计算覆盖率。
    注意：如果设置了 safe_gap，覆盖率会略低于 100%。
    """
    total_area = map_width * map_height
    covered_area = 0

    for area in areas:
        covered_area += (area["x_max"] - area["x_min"]) * (area["y_max"] - area["y_min"])

    return covered_area / total_area


def calculate_min_distance_between_paths(paths):
    """
    计算不同无人机航点之间的最小距离。
    这里计算的是离散航点距离，不是连续轨迹的严格最小距离。
    """
    min_distance = float("inf")
    drone_ids = list(paths.keys())

    for i in range(len(drone_ids)):
        for j in range(i + 1, len(drone_ids)):
            path_a = paths[drone_ids[i]]
            path_b = paths[drone_ids[j]]

            # 跳过基地点，避免所有无人机基地相同导致距离为 0
            for point_a in path_a[1:]:
                for point_b in path_b[1:]:
                    distance = math.sqrt(
                        (point_a[0] - point_b[0]) ** 2 +
                        (point_a[1] - point_b[1]) ** 2
                    )
                    min_distance = min(min_distance, distance)

    return min_distance


def visualize(map_width, map_height, areas, paths, base_point):
    """
    绘制三机二维协同搜索轨迹。
    """
    plt.figure(figsize=(11, 8))

    plt.xlim(-5, map_width + 5)
    plt.ylim(-15, map_height + 5)
    plt.xlabel("X / m")
    plt.ylabel("Y / m")
    plt.title("Three-UAV 2D Cooperative Search with Safety Gap")

    # 绘制搜索区域外框
    plt.plot(
        [0, map_width, map_width, 0, 0],
        [0, 0, map_height, map_height, 0],
        linewidth=2,
        label="mission boundary"
    )

    # 绘制每架无人机负责的区域背景和边界
    for area in areas:
        x_min = area["x_min"]
        x_max = area["x_max"]
        y_min = area["y_min"]
        y_max = area["y_max"]

        plt.axvspan(x_min, x_max, ymin=0.13, ymax=0.96, alpha=0.08)

        plt.axvline(x_min, linestyle="--", linewidth=1)
        plt.axvline(x_max, linestyle="--", linewidth=1)

        center_x = (x_min + x_max) / 2
        plt.text(center_x, map_height - 5, area["drone_id"], ha="center", fontsize=11)

    # 绘制基地点
    plt.scatter(base_point[0], base_point[1], marker="^", s=160, label="base")
    plt.text(base_point[0], base_point[1] - 3, "Base", ha="center", fontsize=10)

    # 绘制每架无人机轨迹
    for drone_id, path in paths.items():
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]

        plt.plot(xs, ys, marker="o", markersize=4, linewidth=1.8, label=drone_id)

        # 搜索起点和终点
        search_start = path[1]
        search_end = path[-1]

        plt.scatter(search_start[0], search_start[1], marker="s", s=80)
        plt.scatter(search_end[0], search_end[1], marker="*", s=140)

        plt.text(search_start[0], search_start[1] + 2, "Start", fontsize=8)
        plt.text(search_end[0], search_end[1] - 3, "End", fontsize=8)

    plt.grid(True)
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.savefig("three_uav_2d_search_enhanced.png", dpi=300)
    plt.show()


def main():
    # 1. 基本参数
    map_width = 100
    map_height = 100
    num_drones = 3
    search_step = 10
    drone_speed = 5
    safe_gap = 2

    # 统一基地点，位于搜索区域下方
    base_point = (50, -10)

    # 2. 区域划分
    areas = divide_area(map_width, map_height, num_drones, safe_gap=safe_gap)

    # 3. 路径生成
    paths = {}

    for area in areas:
        drone_id = area["drone_id"]

        search_path = generate_lawnmower_path(area, search_step)
        full_path = add_base_to_path(search_path, base_point)

        paths[drone_id] = full_path

    # 4. 指标计算
    print("========== 三机二维协同搜索实验 ==========")
    print(f"地图范围: {map_width} m × {map_height} m")
    print(f"无人机数量: {num_drones}")
    print(f"搜索间隔: {search_step} m")
    print(f"安全间隔: {safe_gap} m")
    print("----------------------------------------")

    max_time = 0
    total_length = 0

    for drone_id, path in paths.items():
        length = calculate_path_length(path)
        task_time = length / drone_speed

        total_length += length
        max_time = max(max_time, task_time)

        print(f"{drone_id}:")
        print(f"  总航点数量: {len(path)}")
        print(f"  路径长度: {length:.2f} m")
        print(f"  预计搜索时间: {task_time:.2f} s")

    coverage_rate = calculate_coverage_rate(areas, map_width, map_height)
    min_distance = calculate_min_distance_between_paths(paths)

    print("----------------------------------------")
    print(f"实际覆盖率: {coverage_rate * 100:.2f}%")
    print(f"总路径长度: {total_length:.2f} m")
    print(f"任务完成时间: {max_time:.2f} s")
    print(f"无人机间最小航点距离: {min_distance:.2f} m")
    print("----------------------------------------")
    print("结果图已保存为: three_uav_2d_search_enhanced.png")

    # 5. 可视化
    visualize(map_width, map_height, areas, paths, base_point)


if __name__ == "__main__":
    main()