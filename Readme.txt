

 # 一键启动
src/llm_uav_agent里的launch文件夹用于一键启动gazebo和Micro XRCE-DDS Agent
src/llm_uav_agent/setup.py里修改1.该文件 2.entry points


用来编译后可以直接用ros2 run 命令：ros2 run llm_uav_agent offboard_takeoff

 # 编译完要source
 每次编译完都记得source环境位置。source install/setup.bash
 elif 可以加在bash里 还没加

 # 修改模型文件用于允许无地面站/遥控器解锁起飞，这样跑不了，报错
gedit ~/PX4-Autopilot/ROMFS/px4fmu_common/init.d-posix/airframes/4001_gz_x500

 # 下面这个已经不要了 该回去了
# 允许无地面站/遥控器解锁 (毕设调试核心)
param set COM_RCL_EXCEPT 4
# 允许在无 GPS 锁定情况下解锁 (室内/快速调试)
param set COM_ARM_WO_GPS 1
 # 报错
PX4由于配置冲突或插件缺失挂起了
[Err] [SystemLoader.cc:92] Failed to load system plugin [libGstCameraSystem.so] : Could not find shared library.
 # 已经完成无人机飞五米，还有报错



 v3

 # 1. 禁用数据链路丢失（断开GCS）的保护机制
param set NAV_DLL_ACT 0

# 2. 禁用遥控器丢失的保护机制
param set NAV_RCL_ACT 0

# 3. 允许在没有遥控器的情况下，切换到 Offboard 模式并解锁
param set COM_RCL_EXCEPT 4
