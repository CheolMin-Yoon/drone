from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition, LaunchConfigurationNotEquals
from launch.launch_description_sources import FrontendLaunchDescriptionSource
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description() -> LaunchDescription:
    bringup_share = Path(get_package_share_directory('x650_bringup'))
    mavros_launch = Path(get_package_share_directory('mavros')) / 'launch' / 'apm.launch'
    state_publisher = Path(__file__).with_name('x650_state_publisher.launch.py')

    return LaunchDescription([
        DeclareLaunchArgument(
            'fcu_url',
            default_value='udp://192.168.144.15:14555@192.168.144.14:14550',
        ),
        DeclareLaunchArgument(
            'gcs_url',
            default_value='',
            description='MAVROS link to the ground station',
        ),
        DeclareLaunchArgument('use_mavros', default_value='true'),
        DeclareLaunchArgument(
            'use_controller',
            default_value='false',
            description='Run the X650 velocity controller',
        ),
        DeclareLaunchArgument(
            'request_telemetry',
            default_value=LaunchConfiguration('use_mavros'),
            description='Request Pixhawk telemetry intervals through MAVROS',
        ),
        DeclareLaunchArgument(
            'mavros_system_id',
            default_value='',
            description='Override MAVROS sender ID',
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(state_publisher))),
        GroupAction(condition=IfCondition(LaunchConfiguration('use_mavros')), actions=[
            SetParameter(
                name='system_id',
                value=ParameterValue(LaunchConfiguration('mavros_system_id'), value_type=int),
                condition=LaunchConfigurationNotEquals('mavros_system_id', ''),
            ),
            IncludeLaunchDescription(
                FrontendLaunchDescriptionSource(str(mavros_launch)),
                launch_arguments={
                    'fcu_url': LaunchConfiguration('fcu_url'),
                    'gcs_url': LaunchConfiguration('gcs_url'),
                    'namespace': 'mavros',
                }.items(),
            ),
        ]),
        Node(
            package='x650_bringup',
            executable='telemetry_rates.py',
            parameters=[str(bringup_share / 'param' / 'telemetry.yaml')],
            condition=IfCondition(LaunchConfiguration('request_telemetry')),
            output='screen',
        ),
        Node(
            package='x650_controller',
            executable='velocity_controller_node.py',
            parameters=[str(bringup_share / 'param' / 'controller.yaml')],
            condition=IfCondition(LaunchConfiguration('use_controller')),
            output='screen',
        ),
    ])
