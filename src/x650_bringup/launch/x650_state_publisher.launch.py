from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


MODELS = {'x650': 'x650.urdf', 'sprayer': 'x650_sprayer.urdf'}


def publishers(context):
    model = LaunchConfiguration('model').perform(context)
    description_share = Path(get_package_share_directory('x650_description'))
    robot_description = (description_share / 'urdf' / MODELS[model]).read_text(encoding='utf-8')

    nodes = [
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen',
        ),
    ]
    if model == 'sprayer':
        nodes.append(Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            output='screen',
        ))
    return nodes


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        DeclareLaunchArgument(
            'model',
            default_value='x650',
            choices=list(MODELS),
            description='X650 URDF variant',
        ),
        OpaqueFunction(function=publishers),
    ])
