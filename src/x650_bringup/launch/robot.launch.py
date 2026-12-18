from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition, LaunchConfigurationNotEquals
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description() -> LaunchDescription:
    bringup_share = Path(get_package_share_directory('x650_bringup'))
    mavros_config = Path(get_package_share_directory('mavros')) / 'launch'
    state_publisher = Path(__file__).with_name('x650_state_publisher.launch.py')
    teleop = Path(__file__).with_name('teleop.launch.py')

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
            'use_interface',
            default_value='true',
            description='Publish the X650 pose and velocity markers',
        ),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument(
            'use_controller',
            default_value='false',
            description='Run the X650 velocity controller',
        ),
        DeclareLaunchArgument(
            'use_joystick',
            default_value='false',
            description='Run the DualSense joystick input that publishes /cmd_vel',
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
        SetParameter(
            name='use_sim_time',
            value=ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool),
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(state_publisher))),
        GroupAction(condition=IfCondition(LaunchConfiguration('use_mavros')), actions=[
            SetParameter(
                name='system_id',
                value=ParameterValue(LaunchConfiguration('mavros_system_id'), value_type=int),
                condition=LaunchConfigurationNotEquals('mavros_system_id', ''),
            ),
            # mavros apm.launch와 같은 노드에 x650 덮어쓰기 설정을 마지막으로 더한다.
            Node(
                package='mavros',
                executable='mavros_node',
                namespace='mavros',
                parameters=[
                    {
                        'fcu_url': LaunchConfiguration('fcu_url'),
                        'gcs_url': LaunchConfiguration('gcs_url'),
                        'tgt_system': 1,
                        'tgt_component': 1,
                        'fcu_protocol': 'v2.0',
                    },
                    str(mavros_config / 'apm_pluginlists.yaml'),
                    str(mavros_config / 'apm_config.yaml'),
                    str(bringup_share / 'param' / 'mavros.yaml'),
                ],
                output='screen',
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
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(teleop)),
            condition=IfCondition(LaunchConfiguration('use_joystick')),
        ),
        Node(
            package='x650_interface',
            executable='state_interface_node.py',
            parameters=[str(bringup_share / 'param' / 'telemetry.yaml')],
            condition=IfCondition(LaunchConfiguration('use_interface')),
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(bringup_share / 'rviz' / 'flight.rviz')],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ])
