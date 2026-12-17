from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import IfElseSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description() -> LaunchDescription:
    robot_launch = Path(__file__).with_name('robot.launch.py')
    bringup_share = Path(get_package_share_directory('x650_bringup'))
    teleop_share = Path(get_package_share_directory('x650_teleop'))
    return LaunchDescription([
        DeclareLaunchArgument(
            'send_velocity',
            default_value='false',
            description='Enable GUIDED velocity targets',
        ),
        DeclareLaunchArgument(
            'send_manual',
            default_value='false',
            description='Send sticks to an armed STABILIZE vehicle',
        ),
        DeclareLaunchArgument(
            'mavros_system_id',
            default_value=IfElseSubstitution(
                LaunchConfiguration('send_manual'),
                if_value='255',
            ),
            description=(
                'MAVROS sender ID, must match the flight controller GCS ID for pilot input'
            ),
        ),
        DeclareLaunchArgument('use_mavros', default_value='true'),
        DeclareLaunchArgument('use_joy', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('device_id', default_value='0'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(robot_launch)),
            launch_arguments={
                'use_mavros': LaunchConfiguration('use_mavros'),
                'mavros_system_id': LaunchConfiguration('mavros_system_id'),
            }.items(),
        ),
        Node(
            package='joy',
            executable='game_controller_node',
            parameters=[
                str(bringup_share / 'param' / 'joy.yaml'),
                {'device_id': ParameterValue(LaunchConfiguration('device_id'), value_type=int)},
            ],
            condition=IfCondition(LaunchConfiguration('use_joy')),
        ),
        Node(
            package='x650_teleop',
            executable='teleop_joy',
            parameters=[{
                'send_velocity': ParameterValue(
                    LaunchConfiguration('send_velocity'),
                    value_type=bool,
                ),
                'send_manual': ParameterValue(
                    LaunchConfiguration('send_manual'),
                    value_type=bool,
                ),
            }],
            output='screen',
        ),
        Node(package='x650_teleop', executable='flight_view', output='screen'),
        Node(
            package='x650_teleop',
            executable='dualsense_guide',
            parameters=[{'image_path': str(teleop_share / 'rviz' / 'dualsense_guide.png')}],
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(teleop_share / 'rviz' / 'teleop.rviz')],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ])
