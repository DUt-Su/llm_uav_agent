import math


def generate_lawnmower_path(area, step=10):
    """
    根据给定区域生成弓字形搜索路径。
    输入 area:
    {
      "drone_id": "uav_0",
      "x_min": 0,
      "x_max": 32,
      "y_min": 0,
      "y_max": 100
    }
    输出:
    [(x1, y1), (x2, y2), ...]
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

    # 如果 step 不能刚好走到 y_max，则补充最后一条边界线，避免顶部漏扫。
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
    将基地点加入路径开头，模拟无人机从基地出发。
    """
    return [base_point] + path


def calculate_path_length(path):
    """
    计算路径总长度。
    """
    length = 0.0

    for i in range(1, len(path)):
        x1, y1 = path[i - 1]
        x2, y2 = path[i]
        length += math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    return length


def generate_paths_from_areas(areas, search_step=10, base_points=None):
    """
    根据 LLM 分配的区域生成每架无人机的搜索路径。
    """
    paths = {}

    for area in areas:
        drone_id = area["drone_id"]
        search_path = generate_lawnmower_path(area, step=search_step)

        if base_points and drone_id in base_points:
            full_path = add_base_to_path(search_path, base_points[drone_id])
        else:
            full_path = search_path

        paths[drone_id] = full_path

    return paths


def calculate_coverage_rate(areas, map_width, map_height):
    """
    根据实际分配面积估计覆盖率。
    如果存在 safe_gap，覆盖率会低于 100%。
    """
    total_area = map_width * map_height
    covered_area = 0.0

    for area in areas:
        covered_area += (area["x_max"] - area["x_min"]) * (area["y_max"] - area["y_min"])

    return covered_area / total_area


def calculate_min_distance_between_paths(paths):
    """
    计算不同无人机离散航点之间的最小距离。
    如果存在基地点，默认跳过第一个点，避免共用基地导致距离为 0。
    """
    min_distance = float("inf")
    drone_ids = list(paths.keys())

    for i in range(len(drone_ids)):
        for j in range(i + 1, len(drone_ids)):
            path_a = paths[drone_ids[i]]
            path_b = paths[drone_ids[j]]

            for point_a in path_a[1:]:
                for point_b in path_b[1:]:
                    distance = math.sqrt(
                        (point_a[0] - point_b[0]) ** 2 +
                        (point_a[1] - point_b[1]) ** 2
                    )
                    min_distance = min(min_distance, distance)

    return min_distance
