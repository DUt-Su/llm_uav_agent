from agent_context import build_agent_context, context_to_json
from llm_planner import build_prompt, get_mock_llm_plan, call_openai_llm
from plan_parser import parse_plan, extract_areas_from_plan
from safety_checker import safety_check_plan
from path_generator import (
    generate_paths_from_areas,
    calculate_path_length,
    calculate_coverage_rate,
    calculate_min_distance_between_paths
)
from visualize_search import visualize_search


def main(use_real_llm=False):
    # =========================
    # 1. 构建 Agent Context
    # =========================
    context = build_agent_context()

    print("========== Step 1: Agent Context ==========")
    print(context_to_json(context))

    # =========================
    # 2. 构造 Prompt 并获取 LLM 任务计划
    # =========================
    prompt = build_prompt(context)

    print("\n========== Step 2: Prompt Builder ==========")
    print(prompt)

    print("\n========== Step 3: LLM Task Plan ==========")

    if use_real_llm:
        plan_text = call_openai_llm(prompt)
    else:
        # 先用 mock 保证流程稳定跑通。
        plan_text = get_mock_llm_plan()

    print(plan_text)

    # =========================
    # 3. 解析 LLM 输出
    # =========================
    print("\n========== Step 4: Plan Parser ==========")

    try:
        plan = parse_plan(plan_text)
        print("JSON parse success.")
    except ValueError as e:
        print(e)
        return

    # =========================
    # 4. 安全校验
    # =========================
    print("\n========== Step 5: Safety Checker ==========")

    safety_result = safety_check_plan(plan, context)

    for msg in safety_result["messages"]:
        print("-", msg)

    if not safety_result["passed"]:
        print("Safety check failed. Plan rejected.")
        return

    print("Safety check passed. Plan accepted.")

    # =========================
    # 5. 从任务计划中提取搜索区域
    # =========================
    print("\n========== Step 6: Extract Areas ==========")
    areas = extract_areas_from_plan(plan)

    for area in areas:
        print(area)

    # =========================
    # 6. 生成弓字形搜索路径
    # =========================
    print("\n========== Step 7: Generate Search Paths ==========")

    map_width = context["map_info"]["width"]
    map_height = context["map_info"]["height"]
    search_step = 10
    drone_speed = 5

    base_points = {
        "uav_0": (45, -10),
        "uav_1": (50, -10),
        "uav_2": (55, -10)
    }

    paths = generate_paths_from_areas(
        areas=areas,
        search_step=search_step,
        base_points=base_points
    )

    max_time = 0
    total_length = 0

    for drone_id, path in paths.items():
        length = calculate_path_length(path)
        task_time = length / drone_speed

        total_length += length
        max_time = max(max_time, task_time)

        print(f"{drone_id}:")
        print(f"  航点数量: {len(path)}")
        print(f"  路径长度: {length:.2f} m")
        print(f"  预计搜索时间: {task_time:.2f} s")

    coverage_rate = calculate_coverage_rate(areas, map_width, map_height)
    min_distance = calculate_min_distance_between_paths(paths)

    print("----------------------------------------")
    print(f"实际覆盖率: {coverage_rate * 100:.2f}%")
    print(f"总路径长度: {total_length:.2f} m")
    print(f"任务完成时间: {max_time:.2f} s")
    print(f"无人机间最小航点距离: {min_distance:.2f} m")

    # =========================
    # 7. 可视化
    # =========================
    print("\n========== Step 8: Visualization ==========")
    visualize_search(
        map_width=map_width,
        map_height=map_height,
        areas=areas,
        paths=paths,
        base_points=base_points,
        save_path="llm_three_uav_2d_search.png"
    )


if __name__ == "__main__":
    # 默认 False：不调用真实 API，先跑通整个闭环。
    # 想真实调用 LLM 时改成 True。
    main(use_real_llm=False)
