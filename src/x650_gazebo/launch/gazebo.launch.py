import os
from pathlib import Path
from shutil import which

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, ExecuteProcess
from launch.actions import IncludeLaunchDescription, OpaqueFunction
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


# 실기 파라미터 중 비행 거동만 SITL에 적용한다. 출력 방식, 통신, 센서 보정, 페일세이프는 제외한다.
FLIGHT_PARAM_PREFIXES = (
    'ANGLE_MAX', 'ATC_', 'DISARM_DELAY', 'FRAME_', 'GUID_', 'INS_ACCEL_FILTER',
    'INS_GYRO_FILTER', 'LAND_', 'LOIT_', 'MOT_', 'PILOT_', 'PSC_', 'RTL_', 'TKOFF_', 'WPNAV_',
)
EXCLUDED_PARAMS = ('MOT_PWM_MAX', 'MOT_PWM_MIN', 'MOT_PWM_TYPE')


def write_flight_params(source: Path, target: Path) -> int:
    lines = []
    for line in source.read_text(encoding='utf-8').splitlines():
        name = line.replace(',', ' ').split(maxsplit=1)[0] if line.strip() else ''
        if name.startswith(FLIGHT_PARAM_PREFIXES) and name not in EXCLUDED_PARAMS:
            lines.append(line)
    target.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return len(lines)


def launch_simulation(context):
    ardupilot_dir = Path(
        LaunchConfiguration('ardupilot_dir').perform(context),
    ).expanduser().resolve()
    gazebo_dir = Path(LaunchConfiguration('gazebo_dir').perform(context)).expanduser().resolve()
    world = Path(LaunchConfiguration('world').perform(context)).expanduser().resolve()
    sitl_workdir = Path(
        LaunchConfiguration('sitl_workdir').perform(context),
    ).expanduser().resolve()

    port = int(LaunchConfiguration('mavros_port').perform(context))
    if not 1 <= port <= 65535:
        raise ValueError('mavros_port must be between 1 and 65535')

    gz = which('gz')
    if gz is None:
        raise RuntimeError('Gazebo Harmonic is required: gz command not found')

    binary = ardupilot_dir / 'build' / 'sitl' / 'bin' / 'arducopter'
    default_params = ardupilot_dir / 'Tools' / 'autotest' / 'default_params'
    gazebo_share = Path(get_package_share_directory('x650_gazebo'))
    description_share = Path(get_package_share_directory('x650_description'))
    copter_params = default_params / 'copter.parm'
    x650_params = gazebo_share / 'config' / 'gazebo-x650.parm'
    vehicle_params = Path(
        LaunchConfiguration('vehicle_params').perform(context),
    ).expanduser().resolve()
    plugin_dir = gazebo_dir / 'build'
    required_files = (
        binary, copter_params, x650_params, vehicle_params, world,
        plugin_dir / 'libArduPilotPlugin.so',
    )
    for path in required_files:
        if not path.is_file():
            raise RuntimeError(f'Required simulation file not found: {path}')
    if not os.access(binary, os.X_OK):
        raise RuntimeError(f'ArduCopter SITL is not executable: {binary}')

    sitl_workdir.mkdir(parents=True, exist_ok=True)
    flight_params = sitl_workdir / 'x650_flight.parm'
    if write_flight_params(vehicle_params, flight_params) == 0:
        raise RuntimeError(f'No flight parameters found in {vehicle_params}')
    gazebo_env = {
        'GZ_SIM_SYSTEM_PLUGIN_PATH': os.pathsep.join((
            str(plugin_dir), os.environ.get('GZ_SIM_SYSTEM_PLUGIN_PATH', ''),
        )).rstrip(os.pathsep),
        # x650 모델, X650 메시(model://x650_description), ardupilot_gazebo 활주로 순으로 찾는다.
        'GZ_SIM_RESOURCE_PATH': os.pathsep.join((
            str(gazebo_share / 'models'), str(description_share.parent),
            str(gazebo_dir / 'models'), str(gazebo_dir / 'worlds'),
            os.environ.get('GZ_SIM_RESOURCE_PATH', ''),
        )).rstrip(os.pathsep),
    }

    gazebo = ExecuteProcess(
        cmd=[gz, 'sim', '-v4', '-r', str(world)],
        additional_env=gazebo_env,
        output='screen',
        on_exit=[EmitEvent(event=Shutdown(reason='Gazebo exited'))],
    )
    sitl = ExecuteProcess(
        cmd=[
            str(binary), '--model', 'JSON', '-I0', '--speedup', '1',
            '--home', LaunchConfiguration('home'),
            '--serial0', f'udpclient:127.0.0.1:{port}',
            '--defaults', ','.join((
                str(copter_params), str(x650_params), str(flight_params),
            )),
        ],
        cwd=str(sitl_workdir),
        output='screen',
        on_exit=[EmitEvent(event=Shutdown(reason='ArduCopter SITL exited'))],
    )

    bringup_share = FindPackageShare('x650_bringup')
    robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([bringup_share, 'launch', 'robot.launch.py']),
        ),
        launch_arguments={
            'fcu_url': f'udp://127.0.0.1:{port}@',
            'use_mavros': 'true',
            'use_interface': 'true',
            'use_controller': LaunchConfiguration('use_controller'),
            'use_joystick': LaunchConfiguration('use_joystick'),
            'rviz': LaunchConfiguration('rviz'),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items(),
    )
    return [gazebo, sitl, robot]


def generate_launch_description() -> LaunchDescription:
    home_dir = Path.home()
    return LaunchDescription([
        DeclareLaunchArgument(
            'ardupilot_dir', default_value=str(home_dir / 'ardupilot'),
            description='ArduPilot source tree containing the built SITL executable',
        ),
        DeclareLaunchArgument(
            'gazebo_dir', default_value=str(home_dir / 'gz_ws' / 'src' / 'ardupilot_gazebo'),
            description='ardupilot_gazebo source tree containing its built plugins',
        ),
        DeclareLaunchArgument(
            'world',
            default_value=PathJoinSubstitution([
                FindPackageShare('x650_gazebo'), 'worlds', 'x650_runway.sdf',
            ]),
            description='Gazebo SDF world path',
        ),
        DeclareLaunchArgument(
            'sitl_workdir',
            default_value=PathJoinSubstitution([
                LaunchConfiguration('ardupilot_dir'), 'sitl_x650_gazebo',
            ]),
            description='Separate working directory for Gazebo SITL parameters and logs',
        ),
        DeclareLaunchArgument(
            'vehicle_params',
            default_value=PathJoinSubstitution([
                FindPackageShare('x650_bringup'), 'param', 'x650_pixhawk.param',
            ]),
            description='Pixhawk parameter dump; only flight tuning entries reach SITL',
        ),
        DeclareLaunchArgument(
            'home', default_value='-35.363262,149.165237,584,0',
            description='SITL home latitude, longitude, altitude and heading',
        ),
        DeclareLaunchArgument(
            'mavros_port', default_value='14555', description='Loopback MAVROS UDP port',
        ),
        DeclareLaunchArgument('use_controller', default_value='true'),
        DeclareLaunchArgument('use_joystick', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        OpaqueFunction(function=launch_simulation),
    ])
