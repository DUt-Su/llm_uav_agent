import json
import os

from agent_context import build_agent_context, context_to_json


def build_prompt(context):
    """
    构造发送给 LLM 的 Prompt。
    重点：要求 LLM 只输出 JSON，避免自然语言解释干扰后续解析。
    """
    context_json = context_to_json(context)

    prompt = f"""
You are a high-level planner for a UAV swarm cooperative search mission.

Given the following Agent Context, generate a task plan in JSON format only.

Requirements:
1. Output valid JSON only. Do not include markdown or explanations.
2. There are exactly 3 UAVs: uav_0, uav_1, uav_2.
3. Divide the 100m x 100m mission area into 3 non-overlapping search areas.
4. Keep the areas inside the mission boundary.
5. Keep a safe gap between adjacent areas according to the context.
6. Each UAV should perform task = "search_area".
7. Each UAV should fly at altitude = 5.
8. The JSON format must be:

{{
  "mission_type": "cooperative_search",
  "assignments": [
    {{
      "drone_id": "uav_0",
      "task": "search_area",
      "area": {{
        "x_min": 0,
        "x_max": 32,
        "y_min": 0,
        "y_max": 100
      }},
      "altitude": 5
    }}
  ]
}}

Agent Context:
{context_json}
"""
    return prompt.strip()


def get_mock_llm_plan():
    """
    无 API 时使用的模拟 LLM 输出。
    这个 JSON 可以直接用于后续 Parser、Safety Checker 和 2D 可视化。
    """
    plan = {
        "mission_type": "cooperative_search",
        "assignments": [
            {
                "drone_id": "uav_0",
                "task": "search_area",
                "area": {
                    "x_min": 0,
                    "x_max": 32,
                    "y_min": 0,
                    "y_max": 100
                },
                "altitude": 5
            },
            {
                "drone_id": "uav_1",
                "task": "search_area",
                "area": {
                    "x_min": 34,
                    "x_max": 66,
                    "y_min": 0,
                    "y_max": 100
                },
                "altitude": 5
            },
            {
                "drone_id": "uav_2",
                "task": "search_area",
                "area": {
                    "x_min": 68,
                    "x_max": 100,
                    "y_min": 0,
                    "y_max": 100
                },
                "altitude": 5
            }
        ]
    }

    return json.dumps(plan, indent=2, ensure_ascii=False)


def call_openai_llm(prompt):
    """
    可选：真实调用 OpenAI API。
    使用前需要：
    1. pip install openai
    2. export OPENAI_API_KEY="你的 API Key"

    如果你现在只是为了 PPT 截图和流程跑通，可以先不用这个函数，直接使用 mock plan。
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("请先运行：pip install openai")

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    if not os.getenv("OPENAI_API_KEY"):
        raise EnvironmentError("未检测到 OPENAI_API_KEY，请先设置环境变量。")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": "You are a UAV swarm planning assistant. Output valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


def generate_plan(use_real_llm=False):
    context = build_agent_context()
    prompt = build_prompt(context)

    print("========== Agent Context ==========")
    print(context_to_json(context))
    print("\n========== Prompt Built ==========")
    print(prompt)

    if use_real_llm:
        print("\n========== Real LLM Output ==========")
        plan_text = call_openai_llm(prompt)
    else:
        print("\n========== Mock LLM Output ==========")
        plan_text = get_mock_llm_plan()

    print(plan_text)
    return plan_text


if __name__ == "__main__":
    # 默认使用 mock，保证没有 API 也能跑通。
    # 如果要真实调用 API，把 False 改成 True。
    generate_plan(use_real_llm=False)
