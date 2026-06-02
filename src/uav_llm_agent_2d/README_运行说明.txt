
Agent Context 构建
→ Prompt Builder
→ LLM 任务计划输出，目前默认使用 Mock LLM JSON，避免 API 配置问题
→ Plan Parser
→ Safety Checker
→ 弓字形搜索路径生成
→ 三机二维搜索可视化

二、文件说明
agent_context.py
生成 Agent Context JSON。

llm_planner.py
构造 Prompt，并输出 LLM JSON 任务计划。默认可使用 mock 输出；如需真实 API，可以改 use_real_llm=True。

plan_parser.py
解析 LLM 输出的 JSON，并提取无人机搜索区域。

safety_checker.py
检查字段完整性、无人机编号、边界、区域重叠、安全间隔和高度。

path_generator.py
根据区域生成弓字形搜索路径，并计算路径长度、覆盖率、最小距离等指标。

visualize_search.py
绘制三机二维协同搜索轨迹图。

main_pipeline.py
主程序，串联全部模块。

三、如何运行
在当前文件夹中运行：

python3 main_pipeline.py

四、依赖
需要安装 matplotlib：

pip3 install matplotlib


