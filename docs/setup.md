# Jetson과 Pixhawk 6X 연결

Jetson의 ROS 2 Humble에서 MAVROS를 실행하고, ArduPilot이 동작하는 Pixhawk 6X에 유선 UDP로 연결한다. 아래 주소와 인터페이스는 이 워크스페이스를 검증한 구성의 예다.

| 장치 | 주소 |
| --- | --- |
| Jetson 유선 포트 | `192.168.144.15/24` |
| Pixhawk 6X | `192.168.144.14`, UDP `14550` |
| Jetson MAVROS 수신 포트 | UDP `14555` |

## ROS 2 환경 확인

```bash
source /opt/ros/humble/setup.bash
ros2 pkg prefix mavros
ros2 pkg prefix rviz2
```

워크스페이스를 빌드한다.

```bash
cd ~/drone
colcon build --symlink-install --packages-up-to x650_bringup
source install/setup.bash
```

MAVROS 시작 시 GeographicLib가 `egm96-5.pgm`을 읽지 못하고, Jetson에 `geographiclib-get-geoids`가 설치돼 있으면 사용자 영역에 모델을 설치할 수 있다. 이미 설치된 경우 `export`만 실행한다.

```bash
geographiclib-get-geoids -p "$HOME/.local/share/GeographicLib" egm96-5
export GEOGRAPHICLIB_GEOID_PATH="$HOME/.local/share/GeographicLib/geoids"
```

## 유선 연결 확인

이 Jetson에는 수동 활성화 방식의 NetworkManager 프로필 `Pixhawk`가 저장돼 있다. 프로필이 이미 활성 상태라면 ping부터 확인한다. 다른 Jetson에서는 실제 유선 인터페이스와 주소에 맞는 프로필을 사용한다.

```bash
nmcli connection up Pixhawk
ip -br addr
ping -c 3 192.168.144.14
```

## MAVROS 확인 및 실행

실기 launch는 기체 모델을 발행하고 MAVROS의 ArduPilot launch를 `mavros` 네임스페이스로 실행한다. 지오이드 환경을 설정한 터미널에서 실행한다. MAVROS가 이미 실행 중이면 `use_mavros:=false`를 붙여 모델 발행만 시작한다. 외부 MAVROS에도 주기 요청이 필요하면 `request_telemetry:=true`를 함께 지정한다. 외부 MAVROS는 `namespace:=mavros`로 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py \
  fcu_url:=udp://192.168.144.15:14555@192.168.144.14:14550
```

기본 실행에서는 `telemetry_rates`가 Pixhawk 연결을 확인한 뒤 MAVROS를 통해 `ATTITUDE`와 `LOCAL_POSITION_NED`는 10 Hz, `SERVO_OUTPUT_RAW`는 5 Hz, `BATTERY_STATUS`는 1 Hz로 요청한다. 재연결하면 같은 요청을 다시 보낸다. 실제 ROS 토픽 주기는 Pixhawk가 데이터를 발행할 수 있는 상태에서 확인한다. [주기 설정](../src/x650_bringup/param/telemetry.yaml)

다른 터미널에서 ROS 환경을 불러오고 상태를 확인한다. MAVROS 토픽은 `/mavros` 아래에 있고 상태 토픽은 `/mavros/state`다. `connected: true`는 MAVROS가 FCU 하트비트를 수신했음을 나타낸다. 센서 데이터는 토픽별로 확인한다.

```bash
source /opt/ros/humble/setup.bash
ros2 topic info /mavros/state --no-daemon --verbose
ros2 topic echo /mavros/state --once
ros2 topic hz /mavros/imu/data
```

## SITL 실행

실기 대신 ArduPilot SITL에 MAVROS를 연결한다. SITL은 Jetson이 아닌 개발 PC에서 실행하며, ArduPilot 저장소의 `ardupilot_sitl`을 같은 워크스페이스나 하위 워크스페이스에 빌드해야 한다. [ArduPilot ROS 2 설치](https://ardupilot.org/dev/docs/ros2.html)

```bash
cd ~/drone
colcon build --symlink-install --packages-up-to x650_sitl
source install/setup.bash
ros2 launch x650_sitl sitl.launch.py
```

[SITL launch](../src/x650_sitl/launch/sitl.launch.py)는 `ardupilot_sitl`의 SITL을 쿼드 X 물리 모델 `x`로 실행하고, ArduPilot 기본값 `copter.parm`에 X형 프레임 설정 `copter-X.parm`을 더한다. 이어서 `robot.launch.py`를 `fcu_url:=tcp://127.0.0.1:5760`으로 포함한다. SITL 인스턴스 번호를 바꾸면 포트가 인스턴스마다 10씩 늘어나므로 `fcu_url`도 함께 바꾼다. `speedup`, `wipe`, `home` 같은 SITL 인자와 `use_controller` 같은 실기 launch 인자는 같은 명령에 그대로 붙인다.

## 속도 제어 노드 실행

`velocity_controller_node.py` 작성 후 워크스페이스를 빌드한다. `use_controller`의 기본값은 `false`다. [제어 설정](../src/x650_bringup/param/controller.yaml)은 초기 SITL 검증용이다.

SITL에 연결한 MAVROS가 실행 중일 때 `base_link` 기준 속도 명령을 사용하도록 설정한다.

```bash
ros2 param set /mavros/setpoint_velocity mav_frame BODY_NED
ros2 param get /mavros/setpoint_velocity mav_frame
```

기존 MAVROS와 모델 발행 launch를 유지하면서 제어 노드를 독립 실행한다.

```bash
ros2 run x650_controller velocity_controller_node.py --ros-args \
  --params-file "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/param/controller.yaml"
```

`robot.launch.py`에서 `use_controller:=true`를 지정해 함께 실행할 수도 있다. MAVROS가 재시작하면 `mav_frame` 설정을 다시 확인한다. 제어 노드를 실행한 상태에서 SITL의 연결 상태, 비행 모드, 속도 제한, 명령 만료를 확인한다.

## 조이스틱 조종

[joystick_node.py](../src/x650_controller/scripts/joystick_node.py) 작성 후 워크스페이스를 빌드한다. 조이스틱이 연결된 PC에서 실행한다.

```bash
ros2 run joy joy_enumerate_devices
ros2 launch x650_bringup teleop.launch.py
```

[joy.yaml](../src/x650_bringup/param/joy.yaml)의 DualSense 매핑을 `/joy`에서 확인한다. L1을 놓았다가 누른 상태에서 스틱 입력에 따라 `/cmd_vel`이 발행되는지 확인한다. SITL 속도 제어 노드와 연결할 때는 같은 ROS 검색 범위에서 조이스틱과 제어 노드를 실행한다. `/cmd_vel`을 사용하는 조종 또는 자율비행 입력은 한 번에 하나를 실행한다.

## X650 모델을 RViz2에서 표시

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch x650_bringup display.launch.py
```

[표시 launch](../src/x650_bringup/launch/display.launch.py)는 `robot_state_publisher`와 RViz2를 실행한다. 모델은 Holybro CAD 기반 X650 프레임이며, RViz2의 고정 프레임은 `base_link`다.
