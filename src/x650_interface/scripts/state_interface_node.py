#!/usr/bin/env python3

from math import isfinite
from time import monotonic

from geometry_msgs.msg import Point, Quaternion, TransformStamped
from mavros_msgs.msg import State
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Imu
from tf2_ros import TransformBroadcaster


class StateInterfaceNode(Node):

    def __init__(self):
        super().__init__('state_interface_node')

        update_hz = self.declare_positive('update_hz')
        self.state_timeout = self.declare_positive('state_timeout_sec')
        self.pose_timeout = self.declare_positive('pose_timeout_sec')

        self.last_state = (0.0, None)
        self.last_odom = (0.0, None)
        self.last_imu = (0.0, None)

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

        self.tf_broadcaster = TransformBroadcaster(self)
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

    def timer_callback(self):
        now = monotonic()
        state_received_at, state = self.last_state
        if (
            state is None
            or not state.connected
            or now - state_received_at >= self.state_timeout
        ):
            return

        odom_received_at, odom = self.last_odom
        if (
            odom is not None
            and now - odom_received_at < self.pose_timeout
            and odom.header.frame_id == 'map'
            and odom.child_frame_id == 'base_link'
        ):
            pose = odom.pose.pose
            self.publish_transform(pose.position, pose.orientation)
            return

        imu_received_at, imu = self.last_imu
        if (
            imu is not None
            and now - imu_received_at < self.pose_timeout
            and imu.orientation_covariance[0] != -1.0
        ):
            self.publish_transform(Point(), imu.orientation)

    def publish_transform(self, position: Point, orientation: Quaternion):
        transform = TransformStamped()
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = 'map'
        transform.child_frame_id = 'base_link'
        transform.transform.translation.x = position.x
        transform.transform.translation.y = position.y
        transform.transform.translation.z = position.z
        transform.transform.rotation = orientation
        self.tf_broadcaster.sendTransform(transform)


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
