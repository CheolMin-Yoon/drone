from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    description_share = Path(get_package_share_directory('x650_description'))
    state_publisher = Path(__file__).with_name('x650_state_publisher.launch.py')

    return LaunchDescription([
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(state_publisher))),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            arguments=['--frame-id', 'x650_preview', '--child-frame-id', 'base_link'],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(description_share / 'rviz' / 'model.rviz')],
            output='screen',
        ),
    ])
