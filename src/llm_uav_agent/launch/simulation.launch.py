import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch_ros.actions import Node
#懒得一个个终端开，s流程化打开gazebo和MicroXRCEAgent
def generate_launch_description():
    # ======= 配置区域：请修改为你自己的 PX4 路径 =======
    PX4_PATH = os.path.expanduser('~/PX4-Autopilot') 
    # ===============================================

    return LaunchDescription([
        # 1. 启动 Micro XRCE-DDS Agent
        ExecuteProcess(
            cmd=['MicroXRCEAgent', 'udp4', '-p', '8888'],
            output='screen'
        ),

        # 2. 启动 PX4 SITL 仿真 (Gazebo Classic)
        # 相当于执行: make px4_sitl gazebo-classic
        ExecuteProcess(
            cmd=['make', 'px4_sitl', 'gz_x500'],
            cwd=PX4_PATH,
            output='screen'
        ),

        # 3. 启动你的 Offboard 控制节点
        Node(
            package='llm_uav_agent',
            executable='offboard_takeoff',
            name='takeoff_node',
            output='screen'
        )
    ])