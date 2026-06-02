from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
import rclpy
from rclpy.node import Node

from px4_msgs.msg import OffboardControlMode, TrajectorySetpoint, VehicleCommand, VehicleStatus

class OffboardTakeoffNode(Node):
    def __init__(self):
        super().__init__('offboard_takeoff_node')

        # 1. QoSi配置，必须与 PX4 匹配
        # qos_profile = QoSProfile(
        #     reliability=ReliabilityPolicy.BEST_EFFORT,
        #     durability=DurabilityPolicy.TRANSIENT_LOCAL,
        #     history=HistoryPolicy.KEEP_LAST,
        #     depth=1
        # )
        # 1. QoSi配置，必须与 PX4 匹配
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,  # <--- 改成 VOLATILE
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # 2. 创建发布器
        self.offboard_control_mode_pub = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', qos_profile)
        self.trajectory_setpoint_pub = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', qos_profile)
        self.vehicle_command_pub = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', qos_profile)

        # 3. 创建订阅器
        self.status_sub = self.create_subscription(VehicleStatus, '/fmu/out/vehicle_status_v3', self.status_callback, qos_profile)

        # 初始化状态变量
        # self.nav_state = VehicleStatus.NAVIGATION_STATE_MAX
        # self.arming_state = VehicleStatus.ARMING_STATE_INIT
        # 设置为0防止不同版本px4_msgs找不到常量
        self.nav_state = 0
        self.arming_state = 0

        self.timer = self.create_timer(0.1, self.timer_callback) # 10Hz 必须稳定发送
        self.offboard_setpoint_counter = 0

    def status_callback(self, msg):
        # 实时更新无人机的导航状态和解锁状态
        self.nav_state = msg.nav_state
        self.arming_state = msg.arming_state
        # 加入下面这行“听诊器”代码：
        self.get_logger().info(f"【收到飞控回传】解锁状态:{self.arming_state}, 导航状态:{self.nav_state}")
        print("good!it is valid")

    def publish_vehicle_command(self, command, param1=0.0, param2=0.0):
        msg = VehicleCommand()
        msg.param1 = param1
        msg.param2 = param2
        msg.command = command
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.vehicle_command_pub.publish(msg)

    def timer_callback(self):
        # A. 必须持续发送心跳
        offboard_msg = OffboardControlMode()
        offboard_msg.position = True
        offboard_msg.velocity = False
        offboard_msg.acceleration = False
        offboard_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_control_mode_pub.publish(offboard_msg)

        # B. 设定目标点
        setpoint_msg = TrajectorySetpoint()
        setpoint_msg.position = [0.0, 0.0, -5.0]
        setpoint_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_setpoint_pub.publish(setpoint_msg)

        # 保证至少发送了 10 个周期的数据再尝试
        if self.offboard_setpoint_counter < 10:
            self.offboard_setpoint_counter += 1
            return

        # C. 逻辑循环：使用状态机，持续尝试直到成功
        # 每隔 10 个 tick (1秒) 检查一次状态并发送命令，防止命令刷屏太快
        if self.offboard_setpoint_counter % 10 == 0:
            
            # 检查是否解锁
            if self.arming_state != VehicleStatus.ARMING_STATE_ARMED:
                self.get_logger().info("PX4 初始化中/等待 EKF 准备... 尝试发送解锁指令 (ARM)")
                self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
            
            # 检查是否切换到了 Offboard 模式
            elif self.nav_state != VehicleStatus.NAVIGATION_STATE_OFFBOARD:
                self.get_logger().info("已解锁！正在尝试切换至 Offboard 模式...")
                self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)

        self.offboard_setpoint_counter += 1

def main(args=None):
    rclpy.init(args=args)
    node = OffboardTakeoffNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("正在退出控制...")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()