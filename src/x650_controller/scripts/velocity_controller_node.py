#!/usr/bin/env python3

from math import hypot, isfinite
from time import monotonic

from geometry_msgs.msg import Twist, TwistStamped
from mavros_msgs.msg import State
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
from rcl_interfaces.srv import GetParameters
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data


class VelocityControllerNode(Node):

    def __init__(self):
        super().__init__('velocity_controller_node')

        update_hz = self.declare_positive('update_hz')
        self.cmd_timeout = self.declare_positive('cmd_timeout_sec')
        self.state_timeout = self.declare_positive('state_timeout_sec')
        self.odom_timeout = self.declare_positive('odom_timeout_sec')
        self.max_horizontal = self.declare_positive('max_horizontal_speed')
        self.max_vertical = self.declare_positive('max_vertical_speed')
        self.max_yaw_rate = self.declare_positive('max_yaw_rate')

        self.last_cmd = (0.0, None)
        self.last_state = (0.0, None)
        self.last_odom = (0.0, None)
        self.frame_ok = False
        self.frame_request = None

        self.cmd_sub = self.create_subscription(
            TwistStamped, 'cmd_vel', self.cmd_vel_callback, 1,
        )
        self.state_sub = self.create_subscription(
            State, 'mavros/state', self.state_callback,
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        self.odom_sub = self.create_subscription(
            Odometry, 'mavros/local_position/odom', self.odom_callback,
            qos_profile_sensor_data,
        )
        self.setpoint_pub = self.create_publisher(
            TwistStamped, 'mavros/setpoint_velocity/cmd_vel', 1,
        )
        self.frame_client = self.create_client(
            GetParameters, 'mavros/setpoint_velocity/get_parameters',
        )

        self.frame_timer = self.create_timer(1.0, self.check_frame)
        self.timer = self.create_timer(1.0 / update_hz, self.timer_callback)

    def declare_positive(self, name: str) -> float:
        value = self.declare_parameter(
            name, Parameter.Type.DOUBLE, ParameterDescriptor(read_only=True),
        ).value
        if not isfinite(value) or value <= 0.0:
            raise ValueError(f'{name} must be positive and finite')
        return value

    def cmd_vel_callback(self, msg: TwistStamped):
        now = monotonic()
        velocity = msg.twist.linear
        angular = msg.twist.angular

        if (
            msg.header.frame_id == 'base_link'
            and all(isfinite(v) for v in (
                velocity.x, velocity.y, velocity.z, angular.z,
            ))
            and angular.x == 0.0 and angular.y == 0.0
            and self.control_ready(now)
        ):
            self.last_cmd = (now, msg)

    def state_callback(self, msg: State):
        self.last_state = (monotonic(), msg)
        if not msg.connected or not msg.armed or msg.mode != 'GUIDED':
            self.last_cmd = (0.0, None)

    def odom_callback(self, msg: Odometry):
        self.last_odom = (monotonic(), msg)

    def check_frame(self):
        self.frame_ok = False

        if self.frame_request is not None:
            if self.frame_request.done():
                try:
                    values = self.frame_request.result().values
                    self.frame_ok = (
                        len(values) == 1
                        and values[0].string_value == 'BODY_NED'
                    )
                except Exception as error:
                    self.get_logger().warning(f'Frame check failed: {error}')
            else:
                self.frame_client.remove_pending_request(self.frame_request)
            self.frame_request = None

        if self.frame_client.service_is_ready():
            self.frame_request = self.frame_client.call_async(
                GetParameters.Request(names=['mav_frame']),
            )
        else:
            self.frame_ok = False

    def control_ready(self, now: float) -> bool:
        state_at, state = self.last_state
        odom_at, odom = self.last_odom

        return (
            self.frame_ok
            and state is not None
            and now - state_at < self.state_timeout
            and state.connected and state.armed and state.mode == 'GUIDED'
            and odom is not None
            and now - odom_at < self.odom_timeout
            and odom.header.frame_id == 'map'
            and odom.child_frame_id == 'base_link'
        )

    def timer_callback(self):
        now = monotonic()

        if not self.control_ready(now):
            self.last_cmd = (0.0, None)
            return

        cmd_at, cmd = self.last_cmd
        if cmd is None:
            return

        if now - cmd_at >= self.cmd_timeout:
            self.publish_setpoint(Twist())
            self.last_cmd = (0.0, None)
            return

        self.publish_setpoint(self.limit_velocity(cmd.twist))

    def limit_velocity(self, twist: Twist) -> Twist:
        limited = Twist()

        horizontal = hypot(twist.linear.x, twist.linear.y)
        scale = self.max_horizontal / max(self.max_horizontal, horizontal)

        limited.linear.x = twist.linear.x * scale
        limited.linear.y = twist.linear.y * scale
        limited.linear.z = max(
            -self.max_vertical, min(self.max_vertical, twist.linear.z),
        )
        limited.angular.z = max(
            -self.max_yaw_rate, min(self.max_yaw_rate, twist.angular.z),
        )

        return limited

    def publish_setpoint(self, twist: Twist):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.twist = twist
        self.setpoint_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    try:
        node = VelocityControllerNode()
        try:
            rclpy.spin(node)
        except (KeyboardInterrupt, ExternalShutdownException):
            pass
        finally:
            node.destroy_node()
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
