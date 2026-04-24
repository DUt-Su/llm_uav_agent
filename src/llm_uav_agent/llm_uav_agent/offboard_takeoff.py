import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from px4_msgs.msg import OffboardControlMode, TrajectorySetpoint, VehicleCommand, VehicleStatus

class OffboardTakeoffNode(Node):
    def __init__(self):
        super().__init__('offboard_takeoff_node')

        # 1. QoSi配置，必须与 PX4 匹配
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,# 允许丢包，保证实时性
            durability=DurabilityPolicy.TRANSIENT_LOCAL,# 延迟订阅者能收到最后消息
            history=HistoryPolicy.KEEP_LAST,# 只保留最新1条
            depth=1
        )


        # 2. 创建发布器：控制模式、目标点、命令
        self.offboard_control_mode_pub = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', qos_profile)
        self.trajectory_setpoint_pub = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', qos_profile)
        self.vehicle_command_pub = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', qos_profile)

        # 3. 创建订阅器：获取飞机状态
        self.status_sub = self.create_subscription(VehicleStatus, '/fmu/out/vehicle_status', self.status_callback, qos_profile)

        self.nav_state = None
        self.timer = self.create_timer(0.1, self.timer_callback) # 10Hz 必须稳定发送
        self.offboard_setpoint_counter = 0

    def status_callback(self, msg):
        self.nav_state = msg.nav_state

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
        # A. 必须持续发送心跳，否则无法切换/维持 Offboard
        offboard_msg = OffboardControlMode()
        offboard_msg.position = True# 使用位置控制
        offboard_msg.velocity = False
        offboard_msg.acceleration = False
        offboard_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_control_mode_pub.publish(offboard_msg)

        # B. 设定目标点：[X, Y, Z] (注意 PX4 坐标系：Z 轴向下，-5.0 代表上升 5 米)
        setpoint_msg = TrajectorySetpoint()
        setpoint_msg.position = [0.0, 0.0, -5.0]
        setpoint_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_setpoint_pub.publish(setpoint_msg)

        # C. 逻辑循环：发满 10 次后尝试切模式并解锁
        if self.offboard_setpoint_counter < 10:
            self.offboard_setpoint_counter += 1
        elif self.offboard_setpoint_counter == 10:
            self.get_logger().info("正在尝试切换至 Offboard 模式并解锁...")
            # 切换到 Offboard 模式 (6 是 Offboard 的代码)
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)
            # 解锁 (ARM)
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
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