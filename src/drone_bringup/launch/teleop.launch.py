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
    description_share = Path(get_package_share_directory('drone_description'))
    return LaunchDescription([
        DeclareLaunchArgument('send_velocity', default_value='false', description='Enable GUIDED velocity targets'),
        DeclareLaunchArgument('send_manual', default_value='false', description='Enable STABILIZE pilot input'),
        DeclareLaunchArgument(
            'mavros_system_id',
            default_value=IfElseSubstitution(LaunchConfiguration('send_manual'), if_value='255'),
            description='MAVROS sender ID, must match the flight controller GCS ID for pilot input',
        ),
        DeclareLaunchArgument('start_mavros', default_value='true'),
        DeclareLaunchArgument('start_joy', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('device_id', default_value='0'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(robot_launch)),
            launch_arguments={
                'start_mavros': LaunchConfiguration('start_mavros'),
                'mavros_system_id': LaunchConfiguration('mavros_system_id'),
            }.items(),
        ),
        Node(
            package='joy',
            executable='game_controller_node',
            parameters=[{'device_id': ParameterValue(LaunchConfiguration('device_id'), value_type=int)}],
            condition=IfCondition(LaunchConfiguration('start_joy')),
        ),
        Node(
            package='drone_control',
            executable='joy_velocity',
            parameters=[{
                'send_velocity': ParameterValue(LaunchConfiguration('send_velocity'), value_type=bool),
                'send_manual': ParameterValue(LaunchConfiguration('send_manual'), value_type=bool),
            }],
            output='screen',
        ),
        Node(package='drone_control', executable='flight_view', output='screen'),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(description_share / 'rviz' / 'teleop.rviz')],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ])
