import math
from time import monotonic

import rclpy
from mavros_msgs.msg import State
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import BatteryState, Imu
from visualization_msgs.msg import Marker, MarkerArray


class DroneMonitor(Node):
    def __init__(self):
        super().__init__('drone_monitor')
        namespace = self.declare_parameter('mavros_namespace', '/').value.rstrip('/')
        self.telemetry = {}
        for name, message_type in (
            ('state', State), ('imu/data', Imu), ('battery', BatteryState)
        ):
            topic = f'{namespace}/{name}'
            self.create_subscription(
                message_type, topic,
                lambda message, key=name: self.telemetry.update({key: (monotonic(), message)}),
                qos_profile_sensor_data,
            )
        self.publisher = self.create_publisher(MarkerArray, '~/markers', 10)
        self.create_timer(0.2, self.publish_markers)

    def recent(self, key, max_age):
        received_at, message = self.telemetry.get(key, (0, None))
        return message if monotonic() - received_at <= max_age else None

    def marker(self, marker_id, marker_type):
        marker = Marker()
        marker.header.frame_id = 'drone_view'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = 'drone_monitor'
        marker.id = marker_id
        marker.type = marker_type
        marker.pose.orientation.w = 1.0
        marker.color.a = 1.0
        return marker

    def publish_markers(self):
        state = self.recent('state', 4)
        imu = self.recent('imu/data', 2)
        battery = self.recent('battery', 10)
        connected = state is not None and state.connected
        attitude_valid = imu is not None and imu.orientation_covariance[0] != -1
        if attitude_valid:
            q = imu.orientation
            norm = math.hypot(q.x, q.y, q.z, q.w)
            attitude_valid = math.isfinite(norm) and norm > 0

        arrow = self.marker(0, Marker.ARROW)
        arrow.scale.x, arrow.scale.y, arrow.scale.z = 0.85, 0.15, 0.20
        arrow.color.r, arrow.color.g, arrow.color.b = 0.15, 0.65, 1.0
        if connected and attitude_valid:
            arrow.pose.orientation.x = q.x / norm
            arrow.pose.orientation.y = q.y / norm
            arrow.pose.orientation.z = q.z / norm
            arrow.pose.orientation.w = q.w / norm
        else:
            arrow.action = Marker.DELETE

        label = self.marker(1, Marker.TEXT_VIEW_FACING)
        label.pose.position.z = 1.1
        label.scale.z = 0.23
        label.color.r, label.color.g, label.color.b = 1.0, 1.0, 1.0
        lines = ['MAVLink connected' if connected else 'Waiting for MAVLink state']
        if connected:
            armed = 'ARMED' if state.armed else 'DISARMED'
            lines.append(f'{state.mode or "Unknown mode"}  |  {armed}')
            if battery is not None and math.isfinite(battery.voltage) and battery.voltage > 0:
                lines.append(f'Battery {battery.voltage:.1f} V')
            else:
                lines.append('Waiting for battery data')
            if not attitude_valid:
                lines.append('Waiting for IMU attitude')
        label.text = '\n'.join(lines)
        self.publisher.publish(MarkerArray(markers=[arrow, label]))


def main():
    rclpy.init()
    node = DroneMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
