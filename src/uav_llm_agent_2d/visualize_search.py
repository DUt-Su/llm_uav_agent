import matplotlib.pyplot as plt


def visualize_search(map_width, map_height, areas, paths, base_points=None, save_path="llm_three_uav_2d_search.png"):
    """
    绘制 LLM 任务计划驱动的三机二维协同搜索轨迹图。
    """
    plt.figure(figsize=(11, 8))

    plt.xlim(-5, map_width + 8)
    plt.ylim(-18, map_height + 6)
    plt.xlabel("X / m")
    plt.ylabel("Y / m")
    plt.title("LLM Agent Generated Three-UAV 2D Cooperative Search Plan")

    # 任务边界
    plt.plot(
        [0, map_width, map_width, 0, 0],
        [0, 0, map_height, map_height, 0],
        linewidth=2,
        label="mission boundary"
    )

    # 子区域
    for area in areas:
        x_min = area["x_min"]
        x_max = area["x_max"]
        y_min = area["y_min"]
        y_max = area["y_max"]

        plt.axvspan(x_min, x_max, ymin=0.17, ymax=0.95, alpha=0.08)
        plt.axvline(x_min, linestyle="--", linewidth=1)
        plt.axvline(x_max, linestyle="--", linewidth=1)

        center_x = (x_min + x_max) / 2
        plt.text(center_x, map_height - 5, area["drone_id"], ha="center", fontsize=11)

    # 基地点
    if base_points:
        for drone_id, point in base_points.items():
            plt.scatter(point[0], point[1], marker="^", s=120)
            plt.text(point[0], point[1] - 3, f"{drone_id} base", ha="center", fontsize=8)

    # 轨迹
    for drone_id, path in paths.items():
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]

        plt.plot(xs, ys, marker="o", markersize=4, linewidth=1.8, label=drone_id)

        # 如果路径包含基地点，则搜索起点是 path[1]；否则是 path[0]
        if base_points:
            search_start = path[1]
        else:
            search_start = path[0]

        search_end = path[-1]

        plt.scatter(search_start[0], search_start[1], marker="s", s=80)
        plt.scatter(search_end[0], search_end[1], marker="*", s=140)

        plt.text(search_start[0], search_start[1] + 2, "Start", fontsize=8)
        plt.text(search_end[0], search_end[1] - 3, "End", fontsize=8)

    plt.grid(True)
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.show()

    print(f"轨迹图已保存为: {save_path}")
