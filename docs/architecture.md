# 구조

패키지 배치, 의존 방향과 노드 동작 기준을 설명한다. 이름과 문서 규칙은 [규칙](conventions.md)에 있다.

## 패키지 배치

| 경로 | 담는 것 |
| --- | --- |
| [src/x650_description/](../src/x650_description/) | X650 URDF, 메시, 모델 미리보기용 RViz 설정 |
| [src/x650_bringup/](../src/x650_bringup/) | 실기 launch, MAVROS·텔레메트리·제어·조이스틱 설정, 실기 Pixhawk 파라미터, RViz2 비행 화면 |
| [src/x650_interface/](../src/x650_interface/) | MAVROS 텔레메트리를 TF와 마커로 바꾸는 읽기 전용 상태 노드 |
| [src/x650_controller/](../src/x650_controller/) | 조이스틱 입력, 속도 목표 검증과 MAVROS 제어 노드 |
| [src/x650_sitl/](../src/x650_sitl/) | ArduPilot `ardupilot_sitl`과 실기 launch를 함께 실행하는 launch |
| [src/x650_gazebo/](../src/x650_gazebo/) | Gazebo X650 모델·world, SITL 파라미터, Gazebo와 JSON SITL 실행 launch |
| [docs/](.) | 실기 연결, 시뮬레이션, 운용, 구조, 인터페이스, 규칙, 문제 해결 |
| `build/`, `install/`, `log/` | 로컬 colcon 산출물 |

ROS 2 패키지는 `src/` 아래에 두고 `package.xml`에 필요한 의존성을 명시한다. colcon 산출물은 [.gitignore](../.gitignore)로 제외한다.

## 의존 방향

```
x650_sitl ──┐
x650_gazebo ┴→ x650_bringup → x650_description, x650_interface, x650_controller, mavros, joy
```

- `x650_bringup`의 [robot.launch.py](../src/x650_bringup/launch/robot.launch.py)가 실기 진입점이다. MAVROS, 기체 모델 발행, `x650_interface`를 실행하고, 인자로 나머지를 켠다.
  - `use_controller`: `x650_controller`의 속도 제어 노드
  - `use_joystick`: 조이스틱 launch. 조이스틱이 다른 PC에 있으면 그 PC에서 조이스틱 launch만 실행한다.
  - `rviz`: 위치와 속도를 표시하는 RViz2
- 미리보기 launch는 기체 모델 발행과 RViz2만 조합한다.
- `x650_sitl`과 `x650_gazebo`는 SITL을 띄우고 `robot.launch.py`에 SITL 주소를 넘긴다. 실기 패키지는 시뮬레이션 패키지에 의존하지 않는다.
- `x650_gazebo`는 `x650_description`의 메시와 `x650_bringup`의 실기 파라미터를 읽는다.
- 상태 및 제어 노드는 코드에 기본값을 두지 않고 실행 시 bringup의 YAML을 받는다.

## 상태 인터페이스 노드

[state_interface_node.py](../src/x650_interface/scripts/state_interface_node.py)는 MAVROS 텔레메트리를 읽어 RViz2에 필요한 TF와 마커를 발행한다. 기체에 명령을 보내지 않는 읽기 전용 노드다.

1. **상태 구독**: `state_callback()`은 `mavros/state`의 마지막 메시지와 수신 시각을 저장한다. 상태 구독은 `TRANSIENT_LOCAL`, 깊이 1이다.
2. **odom·IMU 구독**: `odom_callback()`과 `imu_callback()`도 마지막 메시지와 수신 시각을 저장한다. 센서 구독은 `qos_profile_sensor_data`다. 수신 경과 시간은 `monotonic()`으로, TF 스탬프는 ROS 클록으로 기록한다.
3. **TF 발행**: `timer_callback()`은 MAVROS 연결 상태를 확인하고, 만료 전이고 프레임이 일치하는 odom을 우선 쓴다. odom이 없으면 최신 IMU 자세를 원점에서 표시한다. `publish_transform()`이 `map` → `base_link`를 발행한다.
4. **속도 마커**: `cmd_callback()`은 `/cmd_vel`의 마지막 메시지와 수신 시각을 저장한다. `publish_velocity_markers()`는 주황색 목표와 초록색 실제 선속도를 `/velocity_markers`로 발행하고, 만료·영속도·유효하지 않은 값이면 해당 화살표를 지운다.
5. **후속 단계**: 모터 출력 막대와 연결 상태·배터리 표시. 배터리 잔량은 유효한 `percentage`의 0~1 값을 0~100 %로 바꾼다.

갱신 주기 `update_hz`, 상태 만료 `state_timeout_sec`, odom·IMU 만료 `pose_timeout_sec`, 명령 만료 `cmd_timeout_sec`, 화살표 배율 `velocity_scale`은 [telemetry.yaml](../src/x650_bringup/param/telemetry.yaml)에 둔다. `pose_timeout_sec`는 같은 파일의 `local_position_hz`, `attitude_hz` 주기보다 길어야 한다. 입력·출력 토픽은 [인터페이스](interfaces.md#노드-입출력)에 있다.

노드만 따로 실행할 때는 `robot.launch.py`의 `use_interface`를 끈다. 같은 `map` → `base_link` TF는 한 노드만 발행한다.

```bash
ros2 run x650_interface state_interface_node.py --ros-args \
  --params-file "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/param/telemetry.yaml"
ros2 run tf2_ros tf2_echo map base_link
```

## 속도 제어 노드

[velocity_controller_node.py](../src/x650_controller/scripts/velocity_controller_node.py)는 `/cmd_vel` 목표를 검증하고 MAVROS로 전달한다. 기체의 속도와 자세 제어는 ArduPilot이 한다. 주기, 만료 시간과 속도 제한은 [controller.yaml](../src/x650_bringup/param/controller.yaml)에 둔다.

- 타이머에서 MAVROS 연결, 무장, GUIDED 모드, 최신 odom과 `mav_frame: BODY_NED`를 확인한 뒤에만 목표를 보낸다.
- 수평 속도는 XY 벡터 크기로 제한하고, 수직 속도와 yaw 속도는 각각 제한한다.
- 제어 가능 상태에서 명령이 만료되면 영속도 목표를 한 번 보내고 이전 명령을 버린다.
- 제어 조건이 사라지면 이전 목표를 버리고 새 목표를 받을 때까지 발행하지 않는다.

[ArduPilot Guided Mode](https://ardupilot.org/copter/docs/ac2_guidedmode.html) · [MAVROS 속도 제어](https://github.com/mavlink/mavros/blob/ros2/mavros/src/plugins/setpoint_velocity.cpp)

## 조이스틱 노드

[joystick_node.py](../src/x650_controller/scripts/joystick_node.py)는 `joy/game_controller_node`의 `/joy`를 `/cmd_vel`로 바꾼다. 축, 활성화 버튼, 속도 비례값과 입력 만료 시간은 [joy.yaml](../src/x650_bringup/param/joy.yaml)에 둔다. 활성화 버튼을 놓거나 입력이 만료되면 영속도 목표를 한 번 발행한다. MAVROS 상태 확인과 속도 제한은 속도 제어 노드가 맡는다. [ROS joy 매핑](https://github.com/ros-drivers/joystick_drivers/blob/ros2/joy/README.md)

## 참고한 구조

- ROBOTIS `shape_detector_node.py`는 파라미터와 발행자 준비, 데이터 가공, 타이머 발행의 책임을 나눈다. 상태 노드도 구독, 변환, 발행을 나눠 단계별로 확인한다. [Shape Detector 예제](https://github.com/ROBOTIS-GIT/open_manipulator/blob/main/open_manipulator_playground/scripts/shape_detector_node.py)
- ROBOTIS `omx_trajectory_controller_node.py`는 센서 구독에 `qos_profile_sensor_data`를 쓰고 콜백과 타이머 루프를 나눈다. 상태 노드는 콜백에서 최신 샘플을 저장하고 타이머에서 화면 출력을 만든다. [OMX Trajectory Controller 예제](https://github.com/ROBOTIS-GIT/open_manipulator/blob/main/open_manipulator_playground/scripts/omx_trajectory_controller_node.py)
