import json


def build_agent_context():
    """
    构建给 LLM 使用的 Agent Context。
    当前为二维协同搜索阶段，后续可把 drone_states 替换为 ROS 2 / PX4 实时状态。
    """
    context = {
        "mission": {
            "mission_type": "cooperative_search",
            "goal": "Search the entire 100m x 100m area using three UAVs.",
            "priority": "maximize coverage while maintaining safe separation"
        },
        "map_info": {
            "width": 100,
            "height": 100,
            "boundary": {
                "x_min": 0,
                "x_max": 100,
                "y_min": 0,
                "y_max": 100
            }
        },
        "drone_states": [
            {
                "drone_id": "uav_0",
                "position": [45, -10],
                "battery": 100,
                "status": "idle"
            },
            {
                "drone_id": "uav_1",
                "position": [50, -10],
                "battery": 100,
                "status": "idle"
            },
            {
                "drone_id": "uav_2",
                "position": [55, -10],
                "battery": 100,
                "status": "idle"
            }
        ],
        "safety_constraints": {
            "safe_gap": 2,
            "min_battery": 20,
            "must_stay_within_boundary": True,
            "max_area_overlap": 0
        },
        "environment": {
            "obstacles": []
        },
        "history": {
            "previous_plan": None,
            "execution_feedback": None
        }
    }

    return context


def context_to_json(context):
    return json.dumps(context, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    context = build_agent_context()
    print(context_to_json(context))
