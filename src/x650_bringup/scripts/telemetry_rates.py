#!/usr/bin/env python3

from collections import deque
from math import isfinite
from time import monotonic

from mavros_msgs.msg import State
from mavros_msgs.srv import MessageInterval
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile


class TelemetryRates(Node):

    MESSAGE_IDS = (
        ('attitude_hz', 30),
        ('local_position_hz', 32),
        ('servo_output_hz', 36),
        ('battery_status_hz', 147),
    )
    STATE_TIMEOUT = 2.5
    REQUEST_TIMEOUT = 10.0

    def __init__(self):
        super().__init__('telemetry_rates')
        self.rates = []
        for name, message_id in self.MESSAGE_IDS:
            rate = self.declare_parameter(
                name, Parameter.Type.DOUBLE, ParameterDescriptor(read_only=True),
            ).value
            if not isfinite(rate):
                raise ValueError(f'{name} must be finite')
            self.rates.append((message_id, rate))

        self.last_connected_at = float('-inf')
        self.pending = deque()
        self.request = None
        self.interval_client = self.create_client(MessageInterval, 'mavros/set_message_interval')
        self.state_sub = self.create_subscription(
            State, 'mavros/state', self.state_callback,
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        self.timer = self.create_timer(0.1, self.request_next)

    def state_callback(self, message: State):
        if not message.connected:
            self.last_connected_at = float('-inf')
            self.pending.clear()
            return

        now = monotonic()
        if now - self.last_connected_at >= self.STATE_TIMEOUT:
            self.pending = deque(self.rates)
        self.last_connected_at = now

    def request_next(self):
        now = monotonic()
        if self.request is not None:
            message_id, rate, future, deadline = self.request
            if future.done():
                try:
                    response = future.result()
                except Exception as error:
                    self.get_logger().warning(
                        f'Message {message_id} interval request failed: {error}',
                    )
                else:
                    if not response.success:
                        self.get_logger().warning(
                            f'Pixhawk rejected message {message_id} at {rate} Hz',
                        )
            elif now >= deadline:
                self.interval_client.remove_pending_request(future)
                self.get_logger().warning(f'Message {message_id} interval request timed out')
            else:
                return
            self.request = None

        connected = now - self.last_connected_at < self.STATE_TIMEOUT
        if not connected or not self.pending or not self.interval_client.service_is_ready():
            return

        message_id, rate = self.pending.popleft()
        future = self.interval_client.call_async(
            MessageInterval.Request(message_id=message_id, message_rate=rate),
        )
        # MAVLink acknowledges the command ID, so send one interval request at a time.
        self.request = (message_id, rate, future, now + self.REQUEST_TIMEOUT)


def main():
    rclpy.init()
    try:
        node = TelemetryRates()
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
