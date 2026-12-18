# X650 패키지 설계

## 상태 인터페이스

`x650_interface`는 MAVROS 텔레메트리를 읽어 RViz2에 필요한 TF와 마커를 발행한다. 기체에 명령을 보내지 않는 읽기 전용 노드이며, 첫 목표는 기체의 자세와 위치를 TF로 표시하는 것이다. [현재 텔레메트리 계약](telemetry.md)

## 패키지 구성

| 파일 | 역할 |
| --- | --- |
| [package.xml](../src/x650_interface/package.xml) | 실제로 사용하는 ROS 런타임 의존성을 선언한다. |
| [CMakeLists.txt](../src/x650_interface/CMakeLists.txt) | `install(PROGRAMS ...)`으로 Python 실행 파일을 등록한다. |
| [scripts/state_interface_node.py](../src/x650_interface/scripts/state_interface_node.py) | `StateInterfaceNode`를 정의하고 `state_interface_node` 이름으로 실행한다. |

`x650_bringup`은 MAVROS와 기체 모델, 상태 노드, RViz2를 조합한다. 실기와 공유하는 YAML 설정은 `x650_bringup/param/`에 둔다. 새 노드는 독립 실행으로 검증한 뒤 launch에 추가한다. [저장소 규칙](rule.md#패키지-추가-기준)

## ROBOTIS 예제에서 볼 부분

- `shape_detector_node.py`는 클래스에서 파라미터와 발행자를 준비하고, `process_once()`에서 데이터를 가공하며, `timer_callback()`에서 `PoseArray`를 만들어 발행한다. X650에서도 설정, 데이터 변환, 메시지 발행의 책임을 구분하면 각 단계를 따로 확인할 수 있다. [Shape Detector 예제](https://github.com/ROBOTIS-GIT/open_manipulator/blob/main/open_manipulator_playground/scripts/shape_detector_node.py)
- `omx_trajectory_controller_node.py`는 센서 구독에 `qos_profile_sensor_data`를 사용하고, 콜백과 타이머 실행 루프를 구분한다. X650 상태 노드에서는 구독 콜백에서 수신 시각과 메시지를 저장하고, 타이머에서 최신 샘플을 골라 화면용 출력을 만든다. [OMX Trajectory Controller 예제](https://github.com/ROBOTIS-GIT/open_manipulator/blob/main/open_manipulator_playground/scripts/omx_trajectory_controller_node.py)

## `state_interface_node.py` 작성 순서

1. **실행 진입점을 만든다.** 첫 줄에 Python 3 shebang을 쓰고 `StateInterfaceNode(Node)`와 `main()`을 만든다. `main()`은 `rclpy.init()`, 노드 생성, `rclpy.spin()`, 종료 정리를 맡는다. 파일 끝에서 `__main__`일 때 `main()`을 호출한다.
2. **기체 상태를 구독한다.** `state_callback()`은 `mavros/state`의 마지막 메시지와 수신 시각을 저장한다. 상태 구독에는 `TRANSIENT_LOCAL`과 깊이 1을 사용한다.
3. **odom과 IMU를 구독한다.** `odom_callback()`과 `imu_callback()`도 마지막 메시지와 수신 시각을 저장한다. 센서 구독에는 `qos_profile_sensor_data`를 사용한다. 수신 경과 시간에는 `monotonic()`을 사용하고 TF의 스탬프는 ROS 클록으로 기록한다.
4. **타이머에서 TF를 발행한다.** `timer_callback()`은 먼저 MAVROS 연결 상태를 확인한다. 만료 전이고 프레임이 일치하는 odom을 우선 사용하며, 사용할 수 있는 odom이 없으면 최신 IMU 자세를 사용한다. `publish_transform()`이 선택한 위치와 자세를 `TransformStamped`로 발행한다. 갱신 주기 `update_hz`, 상태 만료 `state_timeout_sec`, odom·IMU 만료 `pose_timeout_sec`는 [telemetry.yaml](../src/x650_bringup/param/telemetry.yaml)의 `state_interface_node`에 두며 코드에 기본값을 두지 않는다. `pose_timeout_sec`는 같은 파일의 `local_position_hz`, `attitude_hz` 주기보다 길어야 한다.
5. **속도 마커를 발행한다.** `cmd_callback()`은 `/cmd_vel`의 마지막 메시지와 수신 시각을 저장한다. `publish_velocity_markers()`는 유효한 TF와 최신 명령·odom에 따라 주황색 목표와 초록색 실제 선속도를 `/velocity_markers`의 `MarkerArray`로 발행한다. `velocity_marker()`에서 `base_link` 기준 화살표의 방향과 크기를 만들고 만료, 영속도, 유효하지 않은 속도는 해당 마커를 지운다. `cmd_timeout_sec`와 `velocity_scale`도 [telemetry.yaml](../src/x650_bringup/param/telemetry.yaml)에 둔다.
6. **모터 마커와 상태 패널을 추가한다.** 모터 출력 막대와 연결 상태·배터리 표시를 추가하는 후속 단계다. 배터리 잔량은 유효한 `percentage`의 0~1 값을 화면에서 0~100%로 바꾼다.

## 입력과 표시 기준

| 입력 | 타입 | 사용 방법 |
| --- | --- | --- |
| `/mavros/state` | `mavros_msgs/msg/State` | 연결 여부로 기체 텔레메트리를 사용할 수 있는지 판단한다. |
| `/mavros/local_position/odom` | `nav_msgs/msg/Odometry` | `map` 기준 `base_link` 위치·자세를 TF에 쓰고, 기체 기준 선속도를 실제 속도 마커에 쓴다. |
| `/mavros/imu/data` | `sensor_msgs/msg/Imu` | odom이 없을 때 자세를 표시한다. `orientation_covariance[0] == -1`이면 자세 추정값을 사용할 수 없다. |
| `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | `base_link` 기준 속도 목표를 미리보기 마커로 표시한다. |
| `/mavros/rc/out` | `mavros_msgs/msg/RCOut` | Pixhawk가 보고한 모터 출력 명령을 막대로 표시한다. |
| `/mavros/battery` | `sensor_msgs/msg/BatteryState` | 상태 패널에서 전압과 잔량을 읽는다. 값이 없거나 오래됐으면 `데이터 없음`을 표시한다. |
| `/mavros/esc_telemetry/telemetry` | `mavros_msgs/msg/ESCTelemetry` | ESC가 실제로 보고한 RPM을 표시하는 단계에서 사용한다. |

TF는 최신 odom이 있으면 위치와 자세를 함께 표시한다. odom 없이 최신 IMU 자세가 있으면 원점에서 회전한다. 기체 데이터가 끊기거나 유효한 자세가 없으면 TF 발행을 중단하고 속도 마커를 지운다. `/cmd_vel`의 목표 속도와 odom의 실측 속도는 별도 마커로 유지한다. 화면에 자세 또는 위치 데이터의 상태를 텍스트로 나타내는 기능은 후속 단계다.

첫 버전의 출력은 TF와 표준 `MarkerArray`로 구성한다. 배터리와 기체 상태도 표준 메시지를 사용한다. 여러 화면이 동일한 가공 상태를 공유하게 되면 그때 공통 상태 메시지를 정의한다.

## 단계별 확인

노드를 포함한 bringup 패키지를 빌드하고 실행 파일을 확인한다. 기존 MAVROS와 같은 ROS 검색 범위에서 노드를 실행한다. 독립 실행 시 기존 `robot.launch.py`의 `use_interface`를 끈다.

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-up-to x650_bringup
source install/setup.bash
ros2 pkg executables x650_interface
ROS_LOCALHOST_ONLY=1 ros2 run x650_interface state_interface_node.py --ros-args \
  --params-file "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/param/telemetry.yaml"
```

1. `ros2 topic echo /mavros/state --once`로 MAVROS의 연결 상태를 확인한다.
2. `robot.launch.py`는 기본적으로 상태 노드를 실행한다. 같은 `map` → `base_link` TF는 한 노드가 발행한다. `ROS_LOCALHOST_ONLY=1 ros2 run tf2_ros tf2_echo map base_link`로 odom이 있을 때 위치와 자세가 갱신되는지, IMU만 있을 때 회전이 반영되는지 확인한다.
3. `rviz:=true`로 [flight.rviz](../src/x650_bringup/rviz/flight.rviz)를 실행하고 Gazebo에서 위치·자세 및 목표·실제 속도 화살표를 확인한다. 모터 막대와 배터리 표시는 후속 단계다. [시뮬레이션 실행과 RViz 설정](setup.md#시뮬레이션-위치와-속도를-rviz2에서-표시)

## 속도 제어 인터페이스

`x650_controller`는 `VelocityControllerNode`에서 목표 속도를 검증하고 MAVROS로 전달한다. ArduPilot이 기체의 속도와 자세를 제어한다. 설정값은 [controller.yaml](../src/x650_bringup/param/controller.yaml)에 둔다. [제어 노드](../src/x650_controller/scripts/velocity_controller_node.py)는 작성 후 실행할 수 있다.

| 방향 | 토픽 | 타입 | 역할 |
| --- | --- | --- | --- |
| 구독 | `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | `base_link` 기준 선속도(m/s), yaw 속도(rad/s) 목표 |
| 구독 | `/mavros/state` | `mavros_msgs/msg/State` | 연결, armed, GUIDED 모드 확인 |
| 구독 | `/mavros/local_position/odom` | `nav_msgs/msg/Odometry` | 위치 추정 수신 상태 확인 |
| 발행 | `/mavros/setpoint_velocity/cmd_vel` | `geometry_msgs/msg/TwistStamped` | 제한된 속도 목표 |

구독 콜백에서 유효한 입력과 수신 시각을 저장한다. 타이머에서 MAVROS 연결, armed, GUIDED 모드, 최신 odom 및 `mav_frame: BODY_NED`를 확인한 뒤 속도 목표를 전달한다. 수평 속도는 XY 벡터 크기로 제한하고, 수직 속도와 yaw 속도는 각각 제한한다. 제어 가능 상태에서 명령이 만료되면 영속도 목표를 보내고 이전 명령을 폐기한다. 제어 조건이 사라지면 이전 목표를 폐기하며, 새 목표를 받을 때까지 발행을 중단한다. [ArduPilot Guided Mode](https://ardupilot.org/copter/docs/ac2_guidedmode.html) · [MAVROS 속도 제어](https://github.com/mavlink/mavros/blob/ros2/mavros/src/plugins/setpoint_velocity.cpp)

노드는 `velocity_controller_node` 이름으로 파라미터를 선언한다. YAML의 주기와 제한값은 초기 SITL 검증용 설정이다. 작성 순서는 파라미터 선언, 구독과 발행자 생성, 제어 조건 확인, 속도 제한과 명령 만료 처리, SITL 검증이다. [제어 실행 절차](setup.md#속도-제어-노드-실행)

## 조이스틱 조종

`joystick_node`는 `joy/game_controller_node`가 발행하는 `/joy`의 `sensor_msgs/msg/Joy`를 받아 `/cmd_vel`의 `geometry_msgs/msg/TwistStamped`로 변환한다. 축, 활성화 버튼, 속도 비례값과 입력 만료 시간은 [joy.yaml](../src/x650_bringup/param/joy.yaml)에 둔다. [ROS joy 매핑](https://github.com/ros-drivers/joystick_drivers/blob/ros2/joy/README.md)

DualSense 오른쪽 스틱은 XY 이동, 왼쪽 스틱은 Z 이동과 yaw 회전을 맡으며 L1을 누른 동안 목표를 발행한다. 시작하거나 입력이 끊긴 후에는 L1을 놓았다가 다시 눌러야 입력이 활성화된다. 활성화 버튼을 놓거나 입력이 만료되면 영속도 목표를 한 번 발행한다. MAVROS 상태 확인과 기체 속도 제한은 `velocity_controller_node`가 담당한다. [조종 실행](setup.md#조이스틱-조종)
