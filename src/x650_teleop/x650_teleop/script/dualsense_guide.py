from PIL import Image as PillowImage
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import Image


def main():
    rclpy.init()
    node = Node('dualsense_guide')
    try:
        image_path = node.declare_parameter('image_path', '').value
        with PillowImage.open(image_path) as source:
            rgb = source.convert('RGB')
            message = Image(
                height=rgb.height,
                width=rgb.width,
                encoding='rgb8',
                step=rgb.width * 3,
                data=rgb.tobytes(),
            )
        publisher = node.create_publisher(
            Image, 'dualsense_guide',
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        publisher.publish(message)
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
