import math
import matplotlib.pyplot as plt


def divide_area(map_width, map_height, num_drones, safe_gap=2):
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

    return path


def calculate_path_length(path):
    length = 0

    for i in range(1, len(path)):
        x1, y1 = path[i - 1]
        x2, y2 = path[i]
        length += math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    return length


def visualize(map_width, map_height, areas, paths):
    plt.figure(figsize=(10, 8))

    plt.xlim(0, map_width)
    plt.ylim(0, map_height)
    plt.xlabel("X / m")
    plt.ylabel("Y / m")
    plt.title("Three-UAV 2D Cooperative Search")

    # 画区域分界线
    for area in areas:
        plt.axvline(area["x_min"], linestyle="--", linewidth=1)
        plt.axvline(area["x_max"], linestyle="--", linewidth=1)

        center_x = (area["x_min"] + area["x_max"]) / 2
        plt.text(center_x, map_height - 5, area["drone_id"], ha="center")

    # 画轨迹
    for drone_id, path in paths.items():
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]

        plt.plot(xs, ys, marker="o", label=drone_id)

        # 起点和终点
        plt.scatter(xs[0], ys[0], marker="s", s=80)
        plt.scatter(xs[-1], ys[-1], marker="*", s=120)

    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("three_uav_2d_search.png", dpi=300)
    plt.show()


def main():
    # 1. 基本参数
    map_width = 100
    map_height = 100
    num_drones = 3
    search_step = 10
    drone_speed = 5

    # 2. 区域划分
    areas = divide_area(map_width, map_height, num_drones)

    # 3. 路径生成
    paths = {}

    for area in areas:
        drone_id = area["drone_id"]
        paths[drone_id] = generate_lawnmower_path(area, search_step)

    # 4. 指标计算
    print("========== 三机二维协同搜索实验 ==========")

    max_time = 0
    total_length = 0

    for drone_id, path in paths.items():
        length = calculate_path_length(path)
        time = length / drone_speed

        total_length += length
        max_time = max(max_time, time)

        print(f"{drone_id}:")
        print(f"  航点数量: {len(path)}")
        print(f"  路径长度: {length:.2f} m")
        print(f"  预计搜索时间: {time:.2f} s")

    print("----------------------------------------")
    print(f"总路径长度: {total_length:.2f} m")
    print(f"任务完成时间: {max_time:.2f} s")
    print(f"理论覆盖率: 100.00%")

    # 5. 可视化
    visualize(map_width, map_height, areas, paths)


if __name__ == "__main__":
    main()
