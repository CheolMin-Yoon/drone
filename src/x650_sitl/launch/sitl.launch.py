from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description() -> LaunchDescription:
    sitl_share = FindPackageShare('ardupilot_sitl')
    default_params = PathJoinSubstitution([sitl_share, 'config', 'default_params'])

    return LaunchDescription([
        DeclareLaunchArgument(
            'fcu_url',
            default_value='tcp://127.0.0.1:5760',
            description='MAVROS link to SITL SERIAL0, add 10 per SITL instance',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([sitl_share, 'launch', 'sitl.launch.py']),
            ),
            launch_arguments={
                'model': 'x',
                'defaults': [
                    PathJoinSubstitution([default_params, 'copter.parm']), ',',
                    PathJoinSubstitution([default_params, 'copter-X.parm']),
                ],
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare('x650_bringup'), 'launch', 'robot.launch.py',
                ]),
            ),
            launch_arguments={'fcu_url': LaunchConfiguration('fcu_url')}.items(),
        ),
    ])
