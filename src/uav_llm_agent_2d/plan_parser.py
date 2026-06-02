import json


def clean_llm_output(plan_text):
    """
    清理 LLM 可能输出的 markdown 代码块。
    例如：
    ```json
    {...}
    ```
    """
    text = plan_text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1).strip()
    elif text.startswith("```"):
        text = text.replace("```", "", 1).strip()

    if text.endswith("```"):
        text = text[:-3].strip()

    return text


def parse_plan(plan_text):
    """
    将 LLM 输出的 JSON 字符串解析为 Python 字典。
    """
    cleaned_text = clean_llm_output(plan_text)

    try:
        plan = json.loads(cleaned_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON 解析失败: {e}")

    return plan


def extract_areas_from_plan(plan):
    """
    从 LLM 任务计划中提取区域，用于后续路径生成。
    """
    areas = []

    for item in plan.get("assignments", []):
        area = item["area"]
        areas.append({
            "drone_id": item["drone_id"],
            "x_min": area["x_min"],
            "x_max": area["x_max"],
            "y_min": area["y_min"],
            "y_max": area["y_max"],
            "altitude": item.get("altitude", 5)
        })

    return areas


if __name__ == "__main__":
    sample = """
    {
      "mission_type": "cooperative_search",
      "assignments": [
        {
          "drone_id": "uav_0",
          "task": "search_area",
          "area": {"x_min": 0, "x_max": 32, "y_min": 0, "y_max": 100},
          "altitude": 5
        }
      ]
    }
    """

    plan = parse_plan(sample)
    print(plan)
    print(extract_areas_from_plan(plan))
