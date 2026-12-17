#!/usr/bin/env python3
import math
from time import monotonic

from geometry_msgs.msg import TwistStamped
from mavros_msgs.msg import ManualControl, PositionTarget, State
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, qos_profile_sensor_data, QoSProfile
from sensor_msgs.msg import Joy
from std_msgs.msg import String


class TeleopJoy(Node):
    JOY_TIMEOUT = 0.3
    STATE_TIMEOUT = 2.5
    ODOM_TIMEOUT = 0.5
    DEADMAN = 9  # SDL LEFTSHOULDER / DualSense L1
    CROSS, CIRCLE, SQUARE, TRIANGLE = range(4)
    UP, DOWN, LEFT, RIGHT = range(11, 15)
    GAINS = (0.25, 0.5, 0.75, 1.0)
    DEFAULT_GAIN = 1
    RELEASE_AXIS = 32767  # INT16_MAX → ArduCopter override 해제

    def __init__(self):
        super().__init__('teleop_joy')
        self.send_velocity = self.declare_parameter(
            'send_velocity', False, ParameterDescriptor(read_only=True)).value
        self.send_manual = self.declare_parameter(
            'send_manual', False, ParameterDescriptor(read_only=True)).value
        if self.send_velocity and self.send_manual:
            raise ValueError('Select only one of send_velocity and send_manual')
        self.sticks = (0.0, 0.0, 0.0, 0.0)
        self.buttons = set()
        self.move_gain = self.DEFAULT_GAIN
        self.yaw_gain = self.DEFAULT_GAIN
        self.precision = False
        self.ready = False
        self.sending = False
        self.joy_time = float('-inf')
        self.state_time = float('-inf')
        self.odom_time = float('-inf')
        self.state = State()
        self.preview = self.create_publisher(TwistStamped, 'cmd_vel', 1)
        self.pilot_preview = self.create_publisher(ManualControl, 'pilot_request', 1)
        self.status = self.create_publisher(String, 'velocity_status', 1)
        if self.send_velocity:
            self.setpoints = self.create_publisher(PositionTarget, 'mavros/setpoint_raw/local', 1)
        if self.send_manual:
            self.manual = self.create_publisher(ManualControl, 'mavros/manual_control/send', 1)
        self.create_subscription(Joy, 'joy', self.on_joy, qos_profile_sensor_data)
        self.create_subscription(
            State, 'mavros/state', self.on_state,
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        self.create_subscription(
            Odometry, 'mavros/local_position/odom', self.on_odom, qos_profile_sensor_data,
        )
        self.create_timer(0.05, self.update)

    def on_joy(self, message):
        if (len(message.axes) < 4 or len(message.buttons) <= self.DEADMAN
                or not all(math.isfinite(axis) for axis in message.axes[:4])):
            self.joy_time = float('-inf')
            self.ready = False
            return
        now = monotonic()
        buttons = {index for index, value in enumerate(message.buttons) if value == 1}
        if now - self.joy_time >= self.JOY_TIMEOUT:
            self.ready = False
        else:
            self.update_gains(buttons - self.buttons)
        self.buttons = buttons
        self.sticks = tuple(max(-1.0, min(1.0, axis)) for axis in message.axes[:4])
        self.joy_time = now

    def update_gains(self, pressed):
        if self.SQUARE in pressed:
            self.move_gain = self.yaw_gain = self.DEFAULT_GAIN
            self.precision = False
            return
        if self.TRIANGLE in pressed:
            self.precision = not self.precision
        self.move_gain = self.step_gain(self.move_gain, pressed, self.UP, self.DOWN)
        self.yaw_gain = self.step_gain(self.yaw_gain, pressed, self.RIGHT, self.LEFT)

    def step_gain(self, level, pressed, increase, decrease):
        change = int(increase in pressed) - int(decrease in pressed)
        return max(0, min(len(self.GAINS) - 1, level + change))

    def on_state(self, message):
        self.state = message
        self.state_time = monotonic()

    def on_odom(self, message):
        point = message.pose.pose.position
        if message.child_frame_id == 'base_link' and all(
            math.isfinite(value) for value in (point.x, point.y, point.z)
        ):
            self.odom_time = monotonic()
        else:
            self.odom_time = float('-inf')

    def update(self):
        now = monotonic()
        joy_fresh = now - self.joy_time < self.JOY_TIMEOUT
        boost = int(joy_fresh and self.CROSS in self.buttons)
        modifier = 0.5 if self.precision else 1.0
        move_gain, yaw_gain = (
            self.GAINS[min(level + boost, len(self.GAINS) - 1)] * modifier
            for level in (self.move_gain, self.yaw_gain)
        )
        request = TwistStamped()
        request.header.frame_id = 'base_link'
        request.header.stamp = self.get_clock().now().to_msg()
        if joy_fresh and not self.send_manual:
            left_x, left_y, right_x, right_y = self.sticks
            horizontal_scale = move_gain / max(1.0, math.hypot(right_y, right_x))
            request.twist.linear.x = right_y * horizontal_scale
            request.twist.linear.y = right_x * horizontal_scale
            request.twist.linear.z = left_y * 0.4 * move_gain
            request.twist.angular.z = left_x * 0.8 * yaw_gain
        if not self.send_manual:
            self.preview.publish(request)

        status = self.control_status(now, joy_fresh)
        active = status in ('Sending velocity', 'Sending pilot input')
        if self.send_manual:
            pilot = self.pilot_request(move_gain, yaw_gain) if joy_fresh else ManualControl()
            self.pilot_preview.publish(pilot)
            if active:
                self.manual.publish(pilot)
            elif self.sending:
                release = float(self.RELEASE_AXIS)
                self.manual.publish(ManualControl(x=release, y=release, z=release, r=release))
            status += f' | throttle {pilot.z / 1000:.0%}'
        elif active:
            self.publish_setpoint(request)
        elif self.sending and self.state.connected and self.state.mode == 'GUIDED':
            self.publish_setpoint(request, stop=True)
        self.sending = active
        self.status.publish(String(
            data=f'{status} | move {move_gain:.0%} | yaw gain {yaw_gain:.0%}'
        ))

    def control_status(self, now, joy_fresh):
        if not (self.send_velocity or self.send_manual):
            return 'Preview'
        mode = 'STABILIZE' if self.send_manual else 'GUIDED'
        if (now - self.state_time >= self.STATE_TIMEOUT or not self.state.connected
                or not self.state.armed or self.state.mode != mode):
            self.ready = False
            return f'Waiting for armed {mode}'
        if self.send_velocity and now - self.odom_time >= self.ODOM_TIMEOUT:
            self.ready = False
            return 'Waiting for local position'
        if not joy_fresh or self.CIRCLE in self.buttons:
            self.ready = False
            return 'Controller timeout' if not joy_fresh else 'Control cancelled'
        if self.send_manual:
            if not self.ready and any(abs(axis) > 0.05 for axis in self.sticks):
                return 'Center sticks'
            self.ready = True
            return 'Sending pilot input'
        if self.DEADMAN not in self.buttons:
            self.ready = True
            return 'Hold L1'
        if not self.ready:
            return 'Release L1'
        return 'Sending velocity'

    def pilot_request(self, move_gain, yaw_gain):
        left_x, left_y, right_x, right_y = self.sticks
        # MANUAL_CONTROL 양의 방향은 전방, 오른쪽, 시계 방향
        return ManualControl(
            x=float(round(1000 * right_y * move_gain)),
            y=float(round(-1000 * right_x * move_gain)),
            z=float(round(1000 * max(0.0, left_y))),
            r=float(round(-1000 * left_x * yaw_gain)),
        )

    def publish_setpoint(self, request, stop=False):
        target = PositionTarget()
        target.header = request.header
        target.coordinate_frame = PositionTarget.FRAME_BODY_NED
        target.type_mask = (
            PositionTarget.IGNORE_PX | PositionTarget.IGNORE_PY | PositionTarget.IGNORE_PZ
            | PositionTarget.IGNORE_AFX | PositionTarget.IGNORE_AFY | PositionTarget.IGNORE_AFZ
            | PositionTarget.IGNORE_YAW
        )
        if not stop:
            target.velocity = request.twist.linear
            target.yaw_rate = request.twist.angular.z
        self.setpoints.publish(target)


def main():
    rclpy.init()
    node = TeleopJoy()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
