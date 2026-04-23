

 # 一键启动
src/llm_uav_agent里的launch文件夹用于一键启动gazebo和Micro XRCE-DDS Agent
src/llm_uav_agent/setup.py里修改1.该文件 2.entry points


用来编译后可以直接用ros2 run 命令：ros2 run llm_uav_agent offboard_takeoff

 # 编译完要source
每次编译完都记得source环境位置。source install/setup.bash
elif 可以加在bash里 还没加

 # 已经完成无人机飞五米，还有报错

