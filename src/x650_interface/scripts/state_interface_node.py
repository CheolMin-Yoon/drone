#!/usr/bin/env python3

from math import hypot, isfinite
from time import monotonic

from geometry_msgs.msg import Point, Quaternion, TransformStamped, TwistStamped
from mavros_msgs.msg import State
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Imu
from tf2_ros import TransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray


class StateInterfaceNode(Node):

    def __init__(self):
        super().__init__('state_interface_node')

        update_hz = self.declare_positive('update_hz')
        self.state_timeout = self.declare_positive('state_timeout_sec')
        self.pose_timeout = self.declare_positive('pose_timeout_sec')
        self.cmd_timeout = self.declare_positive('cmd_timeout_sec')
        self.velocity_scale = self.declare_positive('velocity_scale')
        self.marker_lifetime = Duration(seconds=max(self.pose_timeout, self.cmd_timeout)).to_msg()

        self.last_state = (0.0, None)
        self.last_odom = (0.0, None)
        self.last_imu = (0.0, None)
        self.last_cmd = (0.0, None)

        state_qos = QoSProfile(
            depth=1,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.state_sub = self.create_subscription(
            State,
            'mavros/state',
            self.state_callback,
            state_qos,
        )
        self.odom_sub = self.create_subscription(
            Odometry,
            'mavros/local_position/odom',
            self.odom_callback,
            qos_profile_sensor_data,
        )
        self.imu_sub = self.create_subscription(
            Imu,
            'mavros/imu/data',
            self.imu_callback,
            qos_profile_sensor_data,
        )
        self.cmd_sub = self.create_subscription(
            TwistStamped,
            'cmd_vel',
            self.cmd_callback,
            1,
        )

        self.tf_broadcaster = TransformBroadcaster(self)
        self.marker_pub = self.create_publisher(MarkerArray, 'velocity_markers', 1)
        self.timer = self.create_timer(1.0 / update_hz, self.timer_callback)

    def declare_positive(self, name: str) -> float:
        value = self.declare_parameter(
            name, Parameter.Type.DOUBLE, ParameterDescriptor(read_only=True),
        ).value
        if value is None:
            raise ValueError(f'{name} is not set, pass x650_bringup param/telemetry.yaml')
        if not isfinite(value) or value <= 0.0:
            raise ValueError(f'{name} must be positive and finite')
        return value

    def state_callback(self, msg: State):
        self.last_state = (monotonic(), msg)

    def odom_callback(self, msg: Odometry):
        self.last_odom = (monotonic(), msg)

    def imu_callback(self, msg: Imu):
        self.last_imu = (monotonic(), msg)

    def cmd_callback(self, msg: TwistStamped):
        self.last_cmd = (monotonic(), msg)

    def timer_callback(self):
        now = monotonic()
        stamp = self.get_clock().now().to_msg()
        state_received_at, state = self.last_state
        if (
            state is None
            or not state.connected
            or now - state_received_at >= self.state_timeout
        ):
            self.publish_velocity_markers(stamp)
            return

        actual_velocity = None
        odom_received_at, odom = self.last_odom
        if (
            odom is not None
            and now - odom_received_at < self.pose_timeout
            and odom.header.frame_id == 'map'
            and odom.child_frame_id == 'base_link'
        ):
            pose = odom.pose.pose
            self.publish_transform(pose.position, pose.orientation, stamp)
            actual_velocity = odom.twist.twist.linear
        else:
            imu_received_at, imu = self.last_imu
            if (
                imu is None
                or now - imu_received_at >= self.pose_timeout
                or imu.orientation_covariance[0] == -1.0
            ):
                self.publish_velocity_markers(stamp)
                return
            self.publish_transform(Point(), imu.orientation, stamp)

        target_velocity = None
        cmd_received_at, cmd = self.last_cmd
        if (
            cmd is not None
            and now - cmd_received_at < self.cmd_timeout
            and cmd.header.frame_id == 'base_link'
        ):
            target_velocity = cmd.twist.linear
        self.publish_velocity_markers(stamp, target_velocity, actual_velocity)

    def publish_transform(self, position: Point, orientation: Quaternion, stamp):
        transform = TransformStamped()
        transform.header.stamp = stamp
        transform.header.frame_id = 'map'
        transform.child_frame_id = 'base_link'
        transform.transform.translation.x = position.x
        transform.transform.translation.y = position.y
        transform.transform.translation.z = position.z
        transform.transform.rotation = orientation
        self.tf_broadcaster.sendTransform(transform)

    def publish_velocity_markers(self, stamp, target=None, actual=None):
        markers = MarkerArray()
        markers.markers = [
            self.velocity_marker(stamp, 'target_velocity', target, 0.25, (1.0, 0.45, 0.1)),
            self.velocity_marker(stamp, 'actual_velocity', actual, 0.16, (0.2, 0.9, 0.3)),
        ]
        self.marker_pub.publish(markers)

    def velocity_marker(self, stamp, name: str, velocity, height: float, color) -> Marker:
        marker = Marker()
        marker.header.stamp = stamp
        marker.header.frame_id = 'base_link'
        marker.ns = name
        marker.id = 0
        marker.type = Marker.ARROW
        marker.action = Marker.DELETE
        if velocity is None or not all(isfinite(v) for v in (velocity.x, velocity.y, velocity.z)):
            return marker

        x = velocity.x * self.velocity_scale
        y = velocity.y * self.velocity_scale
        z = velocity.z * self.velocity_scale
        length = hypot(x, y, z)
        if not isfinite(length) or length == 0.0:
            return marker

        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        marker.frame_locked = True
        marker.lifetime = self.marker_lifetime
        marker.points = [Point(z=height), Point(x=x, y=y, z=height + z)]
        marker.scale.x = 0.02
        marker.scale.y = 0.05
        marker.scale.z = min(0.08, length * 0.3)
        marker.color.r, marker.color.g, marker.color.b = color
        marker.color.a = 1.0
        return marker


def main(args=None):
    rclpy.init(args=args)
    node = StateInterfaceNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
