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

MAVROS를 실행하는 터미널에서 지오이드 경로를 지정한다. 모델이 없다는 오류가 나면 [문제 해결](troubleshooting.md#mavros가-지오이드-파일을-읽지-못한다)을 따른다.

```bash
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

실기 launch는 기체 모델과 상태 인터페이스를 실행하고 MAVROS를 `mavros` 네임스페이스로 실행한다. MAVROS에는 ArduPilot 기본 설정 `apm_pluginlists.yaml`, `apm_config.yaml`과 이 저장소의 [덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)을 차례로 적용한다. 지오이드 환경을 설정한 터미널에서 실행한다. MAVROS가 이미 실행 중이면 `use_mavros:=false`를 붙여 기존 MAVROS에 상태 인터페이스를 연결한다. 외부 MAVROS에도 주기 요청이 필요하면 `request_telemetry:=true`를 함께 지정한다. 외부 MAVROS는 `namespace:=mavros`로 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py \
  fcu_url:=udp://192.168.144.15:14555@192.168.144.14:14550
```

기본 실행에서는 `telemetry_rates`가 Pixhawk 연결을 확인한 뒤 MAVROS를 통해 `ATTITUDE`와 `LOCAL_POSITION_NED`는 10 Hz, `SERVO_OUTPUT_RAW`는 5 Hz, `BATTERY_STATUS`는 1 Hz로 요청한다. 재연결하면 같은 요청을 다시 보낸다. 실제 ROS 토픽 주기는 Pixhawk가 데이터를 발행할 수 있는 상태에서 확인한다. [주기 설정](../src/x650_bringup/param/telemetry.yaml)

다른 터미널에서 ROS 환경을 불러오고 상태를 확인한다. MAVROS 토픽은 `/mavros` 아래에 있고 상태 토픽은 `/mavros/state`다. `connected: true`는 MAVROS가 FCU 하트비트를 수신했음을 나타낸다. 센서 데이터는 토픽별로 확인한다. 연결이 반복해서 끊기면 [문제 해결](troubleshooting.md#mavros-연결이-주기적으로-끊긴다)을 확인한다.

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

`ardupilot_sitl` 없이 ArduPilot 저장소에서 빌드한 SITL을 직접 실행할 수도 있다. Jetson에서는 ArduCopter SITL 빌드에 약 8분이 걸렸다. SITL이 SERIAL0 MAVLink를 UDP 14555로 보내고 MAVROS가 이를 수신한다.

```bash
git clone --depth 1 --branch Copter-4.7.3 --recurse-submodules --shallow-submodules \
  https://github.com/ArduPilot/ardupilot.git ~/ardupilot
cd ~/ardupilot
./waf configure --board sitl
./waf copter
mkdir -p sitl_x650 && cd sitl_x650
D=~/ardupilot/Tools/autotest/default_params
~/ardupilot/build/sitl/bin/arducopter --model x -I0 --serial0 udpclient:127.0.0.1:14555 \
  --defaults $D/copter.parm,$D/copter-X.parm
```

다른 터미널에서 실기 launch를 SITL 주소로 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py fcu_url:=udp://127.0.0.1:14555@
```

## Gazebo 실행

[x650_gazebo](../src/x650_gazebo/)는 Gazebo Harmonic의 공식 Iris 쿼드콥터 예제, ArduCopter JSON SITL 및 기존 MAVROS bringup을 함께 실행한다. Gazebo 플러그인과 ArduPilot SITL은 각 원본 저장소에서 빌드한다. 현재 Gazebo의 물리 모델은 Iris이며, RViz2에는 이 워크스페이스의 X650 모델을 표시한다. [ArduPilot Gazebo 설치](https://ardupilot.org/dev/docs/sitl-with-gazebo.html)

Gazebo Harmonic은 OSRF 저장소에서 설치한다. ROS 2 Humble의 기본 짝은 Gazebo Fortress이므로 Fortress용 `ros-humble-ros-gz`와 함께 설치하지 않는다. 이 launch는 ROS–Gazebo 브리지를 쓰지 않는다. [Gazebo Harmonic 설치](https://gazebosim.org/docs/harmonic/install_ubuntu/)

```bash
sudo apt-get update
sudo apt-get install curl lsb-release gnupg
sudo curl https://packages.osrfoundation.org/gazebo.gpg \
  --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] \
http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" \
  | sudo tee /etc/apt/sources.list.d/gazebo-stable.list > /dev/null
sudo apt-get update
sudo apt-get install gz-harmonic
sudo apt-get install libgz-sim8-dev rapidjson-dev libopencv-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev \
  gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav gstreamer1.0-gl
gz sim --version
```

플러그인 빌드 의존성을 설치한 후 필요한 플러그인을 빌드한다. 기존 ArduPilot SITL 빌드(`~/ardupilot/build/sitl/bin/arducopter`)를 사용한다.

```bash
mkdir -p ~/gz_ws/src
git clone https://github.com/ArduPilot/ardupilot_gazebo.git ~/gz_ws/src/ardupilot_gazebo
GZ_VERSION=harmonic cmake -S ~/gz_ws/src/ardupilot_gazebo \
  -B ~/gz_ws/src/ardupilot_gazebo/build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build ~/gz_ws/src/ardupilot_gazebo/build -j4
```

기존 SITL 인스턴스와 충돌하지 않도록 종료한 뒤 Gazebo 실행 패키지를 빌드한다. 시뮬레이션 전용 터미널은 실기 ROS 그래프와 분리한다.

```bash
source /opt/ros/humble/setup.bash
cd ~/drone
colcon build --symlink-install --packages-up-to x650_gazebo
source install/setup.bash
export ROS_LOCALHOST_ONLY=1
export ROS_DOMAIN_ID=120
export GEOGRAPHICLIB_GEOID_PATH="$HOME/.local/share/GeographicLib/geoids"
ros2 launch x650_gazebo gazebo.launch.py use_joystick:=true rviz:=true
```

[Gazebo launch](../src/x650_gazebo/launch/gazebo.launch.py)는 Gazebo 플러그인과 모델 경로를 설정하고 기본 `iris_runway.sdf`를 실행한다. ArduPilot은 JSON 백엔드를 사용하며 SERIAL0의 MAVLink를 로컬 UDP 14555로 보내고, MAVROS가 같은 포트에서 수신한다. `ardupilot_dir`, `gazebo_dir`, `world`, `sitl_workdir`, `home`, `mavros_port` 인자로 실행 환경을 지정할 수 있다. `sitl_workdir`는 일반 SITL의 저장된 파라미터와 분리한다. `use_controller`의 기본값은 `true`, `use_joystick`과 `rviz`의 기본값은 `false`다. `/clock` 브리지를 별도로 실행한 구성에서는 `use_sim_time:=true`를 지정할 수 있다.

같은 시뮬레이션 도메인의 다른 터미널에서 `/mavros/state`의 연결 상태와 `/mavros/local_position/odom`의 위치를 확인한다. `mav_frame`은 `BODY_NED`여야 한다. Gazebo에서만 아래 명령으로 GUIDED 모드, 무장, 2 m 이륙을 순서대로 요청한다. 각 요청의 응답과 `/mavros/state`를 확인한 후 다음 요청을 보낸다. 무장 후 10초 안에 이륙하지 않으면 자동으로 해제되므로 무장 직후 이륙을 요청한다. [문제 해결](troubleshooting.md#이륙-요청이-성공했는데-기체가-뜨지-않고-무장이-해제된다)

```bash
source /opt/ros/humble/setup.bash
source ~/drone/install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=120
ros2 param get /mavros/setpoint_velocity mav_frame
ros2 topic echo /mavros/state --once
ros2 topic echo /mavros/local_position/odom --once
ros2 service call /mavros/set_mode mavros_msgs/srv/SetMode "{custom_mode: 'GUIDED'}"
ros2 service call /mavros/cmd/arming mavros_msgs/srv/CommandBool '{value: true}'
ros2 service call /mavros/cmd/takeoff mavros_msgs/srv/CommandTOL '{altitude: 2.0}'
```

이륙 후 DualSense의 L1을 누른 채 속도 목표를 입력한다. `/mavros/setpoint_velocity/cmd_vel`과 실제 odom을 비교하고 Gazebo 동작 및 RViz2의 속도 화살표를 확인한다.

## 시뮬레이션 위치와 속도를 RViz2에서 표시

실내에서 실측 GPS 위치를 확보하기 어려우므로 위치·속도 제어와 시각화는 Gazebo 연동을 우선 검증 환경으로 사용한다. 상태 인터페이스는 시뮬레이션에서 MAVROS가 발행하는 기존 odom과 IMU 토픽을 사용한다.

SITL과 함께 실행하려면 `rviz:=true`를 지정한다.

```bash
ros2 launch x650_sitl sitl.launch.py rviz:=true
```

Gazebo와 MAVROS가 이미 실행 중인 경우, 기체 모델과 상태 인터페이스를 실행하는 bringup이 없으면 동일한 ROS 검색 범위에서 다음과 같이 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py use_mavros:=false rviz:=true
```

`use_interface`의 기본값은 `true`이며 별도 상태 노드가 실행 중이면 `use_interface:=false`를 지정한다. Gazebo의 `/clock`을 ROS 시각으로 공유하는 구성에서는 `use_sim_time:=true`를 함께 지정한다. RViz2는 [flight.rviz](../src/x650_bringup/rviz/flight.rviz)를 읽어 `map` 기준 위치와 자세, 주황색 목표 속도 및 초록색 실제 속도를 표시한다. 목표·실제 화살표는 `base_link` 기준 선속도 벡터를 사용한다. 좌표축 모양의 궤적은 `/mavros/local_position/odom`의 최근 위치다. 착륙 상태의 odom 고도 0은 기체 원점 높이이므로, 격자는 착륙 스키드 바닥에 맞춰 `map` 기준 −0.283 m에 둔다. [텔레메트리 계약](telemetry.md)

기체 모델과 상태 인터페이스가 이미 실행 중이면 RViz2만 추가로 실행할 수 있다.

```bash
rviz2 -d "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/rviz/flight.rviz"
```

## 속도 제어 노드 실행

`velocity_controller_node.py` 작성 후 워크스페이스를 빌드한다. `use_controller`의 기본값은 `false`다. [제어 설정](../src/x650_bringup/param/controller.yaml)은 초기 SITL 검증용이다.

실기 launch는 [MAVROS 덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)으로 `/mavros/setpoint_velocity`의 `mav_frame`을 `BODY_NED`로 지정해 `base_link` 기준 속도 명령을 사용한다. MAVROS가 실행 중일 때 확인한다.

```bash
ros2 param get /mavros/setpoint_velocity mav_frame
```

기존 MAVROS와 모델 발행 launch를 유지하면서 제어 노드를 독립 실행한다.

```bash
ros2 run x650_controller velocity_controller_node.py --ros-args \
  --params-file "$(ros2 pkg prefix x650_bringup)/share/x650_bringup/param/controller.yaml"
```

`robot.launch.py`에서 `use_controller:=true`를 지정해 함께 실행할 수도 있다. 제어 노드가 명령을 보내지 않으면 [문제 해결](troubleshooting.md#제어-노드가-속도-명령을-보내지-않는다)을 확인한다. 제어 노드를 실행한 상태에서 SITL의 연결 상태, 비행 모드, 속도 제한, 명령 만료를 확인한다.

## 조이스틱 조종

[joystick_node.py](../src/x650_controller/scripts/joystick_node.py) 작성 후 워크스페이스를 빌드한다. 조이스틱이 연결된 PC에서 실행한다.

```bash
ros2 run joy joy_enumerate_devices
ros2 launch x650_bringup teleop.launch.py
```

조이스틱이 기체 launch와 같은 PC에 연결되어 있으면 `robot.launch.py`에 `use_joystick:=true`를 지정해 함께 실행한다. [Gazebo launch](../src/x650_gazebo/launch/gazebo.launch.py)도 같은 인자를 `robot.launch.py`로 전달한다.

[joy.yaml](../src/x650_bringup/param/joy.yaml)의 DualSense 매핑을 `/joy`에서 확인한다. L1을 놓았다가 누른 상태에서 스틱 입력에 따라 `/cmd_vel`이 발행되는지 확인한다. SITL 속도 제어 노드와 연결할 때는 같은 ROS 검색 범위에서 조이스틱과 제어 노드를 실행한다. `/cmd_vel`을 사용하는 조종 또는 자율비행 입력은 한 번에 하나를 실행한다.

## X650 모델을 RViz2에서 표시

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch x650_bringup display.launch.py
```

[표시 launch](../src/x650_bringup/launch/display.launch.py)는 `robot_state_publisher`와 RViz2를 실행한다. 모델은 Holybro CAD 기반 X650 프레임이며, RViz2의 고정 프레임은 `base_link`다.
