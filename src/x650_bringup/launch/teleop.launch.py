from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    bringup_share = Path(get_package_share_directory('x650_bringup'))
    joy_params = str(bringup_share / 'param' / 'joy.yaml')

    return LaunchDescription([
        Node(
            package='joy',
            executable='game_controller_node',
            name='game_controller_node',
            parameters=[joy_params],
            output='screen',
        ),
        Node(
            package='x650_controller',
            executable='joystick_node.py',
            parameters=[joy_params],
            output='screen',
        ),
    ])
