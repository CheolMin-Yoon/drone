from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = Path(get_package_share_directory('drone_monitor')) / 'rviz' / 'monitor.rviz'
    return LaunchDescription([
        DeclareLaunchArgument('mavros_namespace', default_value='/'),
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(
            package='drone_monitor',
            executable='monitor',
            parameters=[{'mavros_namespace': LaunchConfiguration('mavros_namespace')}],
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(config)],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ])
