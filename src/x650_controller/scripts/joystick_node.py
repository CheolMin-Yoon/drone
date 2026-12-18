#!/usr/bin/env python3

from math import hypot, isfinite
from time import monotonic

from geometry_msgs.msg import Twist, TwistStamped
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Joy


class JoystickNode(Node):

    def __init__(self):
        super().__init__('joystick_node')

        self.axes = (
            self.declare_index('axis_x'),
            self.declare_index('axis_y'),
            self.declare_index('axis_z'),
            self.declare_index('axis_yaw'),
        )
        self.enable_button = self.declare_index('enable_button')
        self.horizontal_scale = self.declare_positive('horizontal_scale')
        self.vertical_scale = self.declare_positive('vertical_scale')
        self.yaw_scale = self.declare_positive('yaw_scale')
        self.joy_timeout = self.declare_positive('joy_timeout_sec')

        self.last_joy_at = float('-inf')
        self.ready = False
        self.active = False

        self.cmd_pub = self.create_publisher(
            TwistStamped, 'cmd_vel', 1,
        )
        self.joy_sub = self.create_subscription(
            Joy, 'joy', self.joy_callback, qos_profile_sensor_data,
        )
        self.timer = self.create_timer(
            self.joy_timeout / 2.0, self.timer_callback,
        )

    def declare_index(self, name: str) -> int:
        value = self.declare_parameter(
            name, Parameter.Type.INTEGER, ParameterDescriptor(read_only=True),
        ).value

        if value < 0:
            raise ValueError(f'{name} must be non-negative')

        return value

    def declare_positive(self, name: str) -> float:
        value = self.declare_parameter(
            name, Parameter.Type.DOUBLE, ParameterDescriptor(read_only=True),
        ).value

        if not isfinite(value) or value <= 0.0:
            raise ValueError(f'{name} must be positive and finite')

        return value

    def joy_callback(self, msg: Joy):
        now = monotonic()

        if now - self.last_joy_at >= self.joy_timeout:
            self.ready = False
            self.stop()

        if (
            len(msg.axes) <= max(self.axes)
            or len(msg.buttons) <= self.enable_button
        ):
            self.ready = False
            self.stop()
            return

        values = [msg.axes[index] for index in self.axes]

        if not all(isfinite(value) and -1.0 <= value <= 1.0 for value in values):
            self.ready = False
            self.stop()
            return

        self.last_joy_at = now

        if msg.buttons[self.enable_button] == 0:
            self.ready = True
            self.stop()
            return

        if msg.buttons[self.enable_button] != 1 or not self.ready:
            self.ready = False
            self.stop()
            return

        x, y, z, yaw = values
        scale = self.horizontal_scale / max(1.0, hypot(x, y))

        twist = Twist()
        twist.linear.x = x * scale
        twist.linear.y = y * scale
        twist.linear.z = z * self.vertical_scale
        twist.angular.z = yaw * self.yaw_scale

        self.publish_command(twist)
        self.active = True

    def timer_callback(self):
        if monotonic() - self.last_joy_at >= self.joy_timeout:
            self.ready = False
            self.stop()

    def stop(self):
        if self.active:
            self.publish_command(Twist())
            self.active = False

    def publish_command(self, twist: Twist):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.twist = twist
        self.cmd_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    try:
        node = JoystickNode()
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
