def check_required_fields(plan):
    """
    检查 LLM 输出是否包含必要字段。
    """
    if "mission_type" not in plan:
        return False, "缺少 mission_type 字段"

    if "assignments" not in plan:
        return False, "缺少 assignments 字段"

    if not isinstance(plan["assignments"], list):
        return False, "assignments 必须是列表"

    required_assignment_fields = ["drone_id", "task", "area", "altitude"]
    required_area_fields = ["x_min", "x_max", "y_min", "y_max"]

    for item in plan["assignments"]:
        for field in required_assignment_fields:
            if field not in item:
                return False, f"{item} 缺少字段: {field}"

        for field in required_area_fields:
            if field not in item["area"]:
                return False, f"{item['drone_id']} 的 area 缺少字段: {field}"

    return True, "字段完整性检查通过"


def check_drone_ids(plan, expected_ids=None):
    """
    检查是否刚好包含 uav_0、uav_1、uav_2。
    """
    if expected_ids is None:
        expected_ids = {"uav_0", "uav_1", "uav_2"}

    actual_ids = {item["drone_id"] for item in plan["assignments"]}

    if actual_ids != expected_ids:
        return False, f"无人机编号不匹配，期望 {expected_ids}，实际 {actual_ids}"

    return True, "无人机编号检查通过"


def check_boundary(plan, boundary):
    """
    检查所有区域是否在地图边界内。
    """
    for item in plan["assignments"]:
        drone_id = item["drone_id"]
        area = item["area"]

        if area["x_min"] < boundary["x_min"] or area["x_max"] > boundary["x_max"]:
            return False, f"{drone_id} 的 x 范围越界"

        if area["y_min"] < boundary["y_min"] or area["y_max"] > boundary["y_max"]:
            return False, f"{drone_id} 的 y 范围越界"

        if area["x_min"] >= area["x_max"]:
            return False, f"{drone_id} 的 x_min 必须小于 x_max"

        if area["y_min"] >= area["y_max"]:
            return False, f"{drone_id} 的 y_min 必须小于 y_max"

    return True, "边界检查通过"


def check_area_overlap_and_gap(plan, safe_gap):
    """
    简化版：适用于当前按 x 方向分区的矩形区域。
    检查相邻区域是否重叠，以及是否满足 safe_gap。
    """
    assignments = sorted(plan["assignments"], key=lambda item: item["area"]["x_min"])

    for i in range(len(assignments) - 1):
        current = assignments[i]
        nxt = assignments[i + 1]

        current_area = current["area"]
        next_area = nxt["area"]

        if next_area["x_min"] < current_area["x_max"]:
            return False, f"{current['drone_id']} 与 {nxt['drone_id']} 区域重叠"

        gap = next_area["x_min"] - current_area["x_max"]
        if gap < safe_gap:
            return False, f"{current['drone_id']} 与 {nxt['drone_id']} 安全间隔不足，当前间隔 {gap:.2f} m"

    return True, "区域重叠与安全间隔检查通过"


def check_altitude(plan, min_altitude=1, max_altitude=20):
    """
    检查飞行高度是否在合理范围内。
    这里是二维实验的任务高度字段，为后续 3D 迁移做准备。
    """
    for item in plan["assignments"]:
        altitude = item["altitude"]
        drone_id = item["drone_id"]

        if altitude < min_altitude or altitude > max_altitude:
            return False, f"{drone_id} 高度不合理: {altitude}"

    return True, "高度检查通过"


def safety_check_plan(plan, context):
    """
    总安全检查入口。
    返回:
    {
      "passed": True/False,
      "messages": [...]
    }
    """
    boundary = context["map_info"]["boundary"]
    safe_gap = context["safety_constraints"]["safe_gap"]

    checks = [
        check_required_fields(plan),
        check_drone_ids(plan),
        check_boundary(plan, boundary),
        check_area_overlap_and_gap(plan, safe_gap),
        check_altitude(plan)
    ]

    messages = []
    for passed, message in checks:
        messages.append(message)
        if not passed:
            return {
                "passed": False,
                "messages": messages
            }

    return {
        "passed": True,
        "messages": messages
    }


if __name__ == "__main__":
    from agent_context import build_agent_context
    from llm_planner import get_mock_llm_plan
    from plan_parser import parse_plan

    context = build_agent_context()
    plan = parse_plan(get_mock_llm_plan())
    result = safety_check_plan(plan, context)

    print(result)
