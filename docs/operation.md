# 운용

실기나 시뮬레이션에 연결한 뒤 RViz2로 기체를 보고, 속도 제어 노드와 조이스틱으로 조종한다. 연결 절차는 [실기 연결](hardware.md)과 [시뮬레이션](simulation.md)에 있다.

```
DualSense → joy → joystick_node → /cmd_vel → velocity_controller_node → MAVROS → ArduPilot
                                      └→ state_interface_node → TF, 속도 화살표 → RViz2
```

## RViz2 표시

실기 launch에 `rviz:=true`를 지정한다. [Gazebo launch](../src/x650_gazebo/launch/gazebo.launch.py)도 같은 인자를 전달한다.

```bash
ros2 launch x650_bringup robot.launch.py rviz:=true
```

MAVROS가 이미 실행 중이고 기체 모델과 상태 인터페이스만 필요하면 같은 ROS 검색 범위에서 `use_mavros:=false`로 실행한다. `use_interface`의 기본값은 `true`이며 별도 상태 노드가 실행 중이면 `use_interface:=false`를 지정한다.

```bash
ros2 launch x650_bringup robot.launch.py use_mavros:=false rviz:=true
```

기체 모델과 상태 인터페이스가 이미 실행 중이면 RViz2만 추가로 실행할 수 있다.

```bash
rviz2 -d "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/rviz/flight.rviz"
```

[flight.rviz](../src/x650_bringup/rviz/flight.rviz)는 `map` 기준 위치와 자세, 주황색 목표 속도와 초록색 실제 속도 화살표, 좌표축 모양의 비행 궤적을 표시한다. 화살표는 `base_link` 기준 선속도 벡터이고 궤적은 `/mavros/local_position/odom`의 최근 위치다. 착륙 상태의 odom 고도 0은 기체 원점 높이이므로 격자는 착륙 스키드 바닥에 맞춰 `map` 기준 −0.283 m에 둔다. 표시 조건은 [인터페이스](interfaces.md#노드-입출력)에 있다.

## 속도 제어

`use_controller:=true`로 [velocity_controller_node.py](../src/x650_controller/scripts/velocity_controller_node.py)를 함께 실행한다. 기본값은 `false`이며 Gazebo launch의 기본값은 `true`다. [제어 설정](../src/x650_bringup/param/controller.yaml)은 SITL 검증용 주기와 제한값이다.

```bash
ros2 launch x650_bringup robot.launch.py use_controller:=true
```

실기 launch는 [MAVROS 덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)으로 `/mavros/setpoint_velocity`의 `mav_frame`을 `BODY_NED`로 지정해 `base_link` 기준 속도 명령을 쓴다. MAVROS가 실행 중일 때 확인한다.

```bash
ros2 param get /mavros/setpoint_velocity mav_frame
```

기존 MAVROS와 모델 발행 launch를 유지하면서 제어 노드만 독립 실행할 수도 있다.

```bash
ros2 run x650_controller velocity_controller_node.py --ros-args \
  --params-file "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/param/controller.yaml"
```

제어 노드는 MAVROS 연결, 무장, GUIDED 모드와 최신 odom을 확인한 뒤에만 목표를 보낸다. 모드 변경, 무장과 이륙은 조종자가 한다. 명령을 보내지 않으면 [문제 해결](troubleshooting.md#제어-노드가-속도-명령을-보내지-않는다)을 확인한다. 동작 기준은 [구조](architecture.md#속도-제어-노드)에 있다.

## 조이스틱 조종

조이스틱이 기체 launch와 같은 PC에 연결되어 있으면 `use_joystick:=true`로 함께 실행한다. 다른 PC에 연결되어 있으면 그 PC에서 조이스틱 launch만 실행한다.

```bash
ros2 run joy joy_enumerate_devices
ros2 launch x650_bringup robot.launch.py use_joystick:=true
ros2 launch x650_bringup teleop.launch.py
```

| 입력 | 동작 |
| --- | --- |
| L1 | 누르고 있는 동안만 목표를 발행한다. 시작 후 또는 입력이 끊긴 후에는 놓았다가 다시 눌러야 한다. |
| 오른쪽 스틱 | 앞뒤, 좌우 이동 |
| 왼쪽 스틱 | 위아래는 상승·하강, 좌우는 yaw 회전 |

[joy.yaml](../src/x650_bringup/param/joy.yaml)의 DualSense 매핑을 `/joy`에서 확인한다. L1을 누른 상태에서 스틱 입력에 따라 `/cmd_vel`이 발행되는지 확인한다. `/cmd_vel`을 쓰는 조종 또는 자율비행 입력은 한 번에 하나만 실행한다.

## X650 모델 미리보기

MAVROS 없이 URDF만 RViz2에서 확인한다.

```bash
ros2 launch x650_bringup display.launch.py
```

[표시 launch](../src/x650_bringup/launch/display.launch.py)는 `robot_state_publisher`와 RViz2를 실행한다. 모델은 Holybro CAD 기반 X650 프레임이며 RViz2의 고정 프레임은 `base_link`다. 모델 출처는 [x650_description](../src/x650_description/README.md)에 있다.
