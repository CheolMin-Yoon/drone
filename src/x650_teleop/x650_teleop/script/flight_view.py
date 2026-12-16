#!/usr/bin/env python3
import math
from time import monotonic

from geometry_msgs.msg import Point, TransformStamped, TwistStamped, Vector3
from mavros_msgs.msg import ManualControl, RCOut, State
from mavros_msgs.srv import MessageInterval
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, qos_profile_sensor_data, QoSProfile
from sensor_msgs.msg import Imu
from tf2_ros import TransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray


class FlightView(Node):
    # X650 Quad X 모터 허브 위치, base_link (전방, 왼쪽), Motor 1~4 순
    MOTOR_HUBS = ((0.230, -0.230), (-0.230, 0.230), (0.230, 0.230), (-0.230, -0.230))

    MESSAGE_RATES = (
        (30, 10.0),  # ATTITUDE, odometry 없을 때 자세 표시용
        (32, 10.0),  # LOCAL_POSITION_NED
        (36, 5.0),   # SERVO_OUTPUT_RAW
    )

    def __init__(self):
        super().__init__('flight_view')
        self.samples = {}
        self.streams = None
        self.stream_request = None
        self.stream_client = self.create_client(MessageInterval, 'mavros/set_message_interval')
        self.markers = self.create_publisher(MarkerArray, 'flight_view', 1)
        self.tf = TransformBroadcaster(self)
        self.create_subscription(
            State, 'mavros/state', self.on_state,
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        for message_type, topic in (
            (Odometry, 'mavros/local_position/odom'),
            (Imu, 'mavros/imu/data'),
            (TwistStamped, 'cmd_vel'),
            (ManualControl, 'pilot_request'),
            (RCOut, 'mavros/rc/out'),
        ):
            self.create_subscription(
                message_type, topic, lambda message, key=topic: self.record(key, message),
                qos_profile_sensor_data,
            )
        self.create_timer(0.1, self.update)

    def on_state(self, message):
        previous = self.fresh('mavros/state', 2.5)
        if message.connected and (previous is None or not previous.connected):
            self.streams = iter(self.MESSAGE_RATES)
        self.record('mavros/state', message)

    def record(self, key, message):
        self.samples[key] = (monotonic(), message)

    def fresh(self, key, timeout=1.0):
        time, message = self.samples.get(key, (float('-inf'), None))
        return message if monotonic() - time < timeout else None

    def update(self):
        stamp = self.get_clock().now().to_msg()
        state = self.fresh('mavros/state', 2.5)
        connected = state is not None and state.connected
        odom = self.fresh('mavros/local_position/odom') if connected else None
        imu = self.fresh('mavros/imu/data') if connected else None
        if odom is not None and odom.child_frame_id != 'base_link':
            odom = None
        if connected:
            self.request_streams()
        self.update_transform(stamp, odom, imu)
        request = self.fresh('cmd_vel')
        pilot = self.fresh('pilot_request')
        outputs = self.fresh('mavros/rc/out') if connected else None

        target = request.twist.linear if request else None
        measured = odom.twist.twist.linear if odom else None
        pilot_vector = (
            Vector3(x=pilot.x / 2000, y=-pilot.y / 2000, z=pilot.z / 2000) if pilot else None
        )
        self.markers.publish(MarkerArray(markers=[
            self.arrow(stamp, 'velocity_request', target, 0.12, (1.0, 0.55, 0.12)),
            self.arrow(stamp, 'velocity_measured', measured, 0.06, (0.2, 0.8, 0.35)),
            self.arrow(stamp, 'pilot_request', pilot_vector, 0.12, (0.6, 0.35, 1.0)),
            *self.motor_bars(stamp, outputs),
        ]))

    def request_streams(self):
        if self.stream_request is not None:
            if not self.stream_request.done():
                return
            if not self.stream_request.result().success:
                self.get_logger().warning('Pixhawk did not accept a telemetry interval request')
            self.stream_request = None
        if self.streams is None or not self.stream_client.service_is_ready():
            return
        stream = next(self.streams, None)
        if stream is None:
            self.streams = None
            return
        message_id, rate = stream
        self.stream_request = self.stream_client.call_async(
            MessageInterval.Request(message_id=message_id, message_rate=rate)
        )

    def update_transform(self, stamp, odom, imu):
        transform = TransformStamped()
        transform.header.stamp = stamp
        transform.header.frame_id = 'map'
        transform.child_frame_id = 'base_link'
        transform.transform.rotation.w = 1.0
        if odom is not None:
            pose = odom.pose.pose
            transform.transform.translation.x = pose.position.x
            transform.transform.translation.y = pose.position.y
            transform.transform.translation.z = pose.position.z
            transform.transform.rotation = pose.orientation
        elif imu is not None and imu.orientation_covariance[0] != -1.0:
            transform.transform.rotation = imu.orientation
        self.tf.sendTransform(transform)

    @staticmethod
    def arrow(stamp, name, velocity, height, color):
        marker = Marker(ns=name, type=Marker.ARROW, frame_locked=True)
        marker.header.frame_id = 'base_link'
        marker.header.stamp = stamp
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.015
        marker.scale.y = 0.035
        marker.scale.z = 0.09
        marker.color.r, marker.color.g, marker.color.b = color
        marker.color.a = 1.0
        if velocity is None or not all(
            math.isfinite(v) for v in (velocity.x, velocity.y, velocity.z)
        ):
            marker.action = Marker.DELETE
        elif math.hypot(velocity.x, velocity.y, velocity.z) < 0.01:
            marker.action = Marker.DELETE
        else:
            marker.points = [
                Point(z=height),
                Point(x=velocity.x, y=velocity.y, z=height + velocity.z),
            ]
        return marker

    def motor_bars(self, stamp, outputs):
        markers = []
        for index, (x, y) in enumerate(self.MOTOR_HUBS):
            marker = Marker(
                ns='motor_output', id=index + 1, type=Marker.CYLINDER, frame_locked=True,
            )
            marker.header.frame_id = 'base_link'
            marker.header.stamp = stamp
            marker.pose.orientation.w = 1.0
            pwm = outputs.channels[index] if outputs and index < len(outputs.channels) else 0
            if not 1000 <= pwm <= 2000:
                marker.action = Marker.DELETE
            else:
                level = (pwm - 1000) / 1000
                height = 0.01 + 0.35 * level
                marker.pose.position = Point(x=x, y=y, z=0.09 + height / 2)
                marker.scale = Vector3(x=0.04, y=0.04, z=height)
                marker.color.r, marker.color.g, marker.color.b = (
                    (0.22, 0.60, 1.0) if level > 0 else (0.50, 0.54, 0.58)
                )
                marker.color.a = 0.90
            markers.append(marker)
        return markers


def main():
    rclpy.init()
    node = FlightView()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
