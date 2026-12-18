# 시뮬레이션

실기 대신 ArduCopter SITL에 같은 MAVROS bringup을 연결한다. SITL은 Pixhawk에 올라가는 ArduPilot 펌웨어를 PC에서 실행한 것이고, 기체의 물리는 SITL 내장 모델 또는 Gazebo가 계산한다. 컨트롤러와 MAVROS는 `fcu_url`만 바뀌고 실기와 같은 토픽을 쓴다.

| 방식 | 물리 모델 | 용도 |
| --- | --- | --- |
| [SITL 단독](#sitl-단독) | ArduPilot 내장 쿼드 X(3 kg, 대각 0.35 m) | 제어 로직, 모드·무장 절차, 명령 만료 확인 |
| [Gazebo](#gazebo) | [X650 Gazebo 모델](simulation_model.md) | X650 질량·추력 기반 비행, 3D 화면, 이후 센서 시뮬레이션 |

RViz2 표시와 조이스틱 조종은 [운용](operation.md)에 있다.

## ArduPilot SITL 빌드

ArduCopter 4.7.3 안정 버전을 받아 SITL을 빌드한다. Jetson Orin에서 약 8분이 걸렸다.

```bash
git clone --depth 1 --branch Copter-4.7.3 --recurse-submodules --shallow-submodules \
  https://github.com/ArduPilot/ardupilot.git ~/ardupilot
cd ~/ardupilot
./waf configure --board sitl
./waf copter
```

## SITL 단독

SITL이 SERIAL0 MAVLink를 UDP 14555로 보내고 MAVROS가 이를 수신한다.

```bash
mkdir -p ~/ardupilot/sitl_x650 && cd ~/ardupilot/sitl_x650
D=~/ardupilot/Tools/autotest/default_params
~/ardupilot/build/sitl/bin/arducopter --model x -I0 --serial0 udpclient:127.0.0.1:14555 \
  --defaults $D/copter.parm,$D/copter-X.parm
```

다른 터미널에서 실기 launch를 SITL 주소로 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py fcu_url:=udp://127.0.0.1:14555@ \
  use_controller:=true use_joystick:=true rviz:=true
```

[SITL launch](../src/x650_sitl/launch/sitl.launch.py)는 ArduPilot ROS 2 패키지 `ardupilot_sitl`이 있는 개발 PC에서 같은 구성을 한 번에 실행한다. 이 Jetson에는 `ardupilot_sitl`이 없어 검증하지 않았다. [ArduPilot ROS 2 설치](https://ardupilot.org/dev/docs/ros2.html)

```bash
ros2 launch x650_sitl sitl.launch.py rviz:=true
```

`x650_sitl`은 쿼드 X 물리 모델 `x`와 `copter.parm`, `copter-X.parm`으로 SITL을 실행하고 `robot.launch.py`를 `fcu_url:=tcp://127.0.0.1:5760`으로 포함한다. SITL 인스턴스 번호를 바꾸면 포트가 인스턴스마다 10씩 늘어나므로 `fcu_url`도 함께 바꾼다.

## Gazebo

[x650_gazebo](../src/x650_gazebo/)는 Gazebo Harmonic의 X650 모델, ArduCopter JSON SITL과 MAVROS bringup을 함께 실행한다. 모델 수치와 근거는 [시뮬레이션 모델](simulation_model.md)에 있다. [ArduPilot Gazebo 연동](https://ardupilot.org/dev/docs/sitl-with-gazebo.html)

### 설치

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

ArduPilot Gazebo 플러그인을 빌드한다. 2026-12-18 Jetson에서는 Gazebo Sim 8.16.0과 `ardupilot_gazebo` `08b6199`를 사용했다.

```bash
mkdir -p ~/gz_ws/src
git clone https://github.com/ArduPilot/ardupilot_gazebo.git ~/gz_ws/src/ardupilot_gazebo
GZ_VERSION=harmonic cmake -S ~/gz_ws/src/ardupilot_gazebo \
  -B ~/gz_ws/src/ardupilot_gazebo/build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build ~/gz_ws/src/ardupilot_gazebo/build -j4
```

### 실행

SITL 단독 실행이 떠 있으면 같은 인스턴스 번호와 UDP 14555를 쓰므로 먼저 종료한다. 시뮬레이션 터미널은 실기 ROS 그래프와 분리한다.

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

[Gazebo launch](../src/x650_gazebo/launch/gazebo.launch.py)는 Gazebo 플러그인과 모델 경로를 설정하고 [x650_runway.sdf](../src/x650_gazebo/worlds/x650_runway.sdf)를 실행한다. ArduPilot은 JSON 백엔드로 Gazebo와 lock-step으로 동작하며 SERIAL0 MAVLink를 UDP 14555로 보낸다. SITL 파라미터는 `copter.parm`, [gazebo-x650.parm](../src/x650_gazebo/config/gazebo-x650.parm), 그리고 `vehicle_params`에서 고른 비행 거동 항목 순으로 적용한다.

| 인자 | 기본값 | 내용 |
| --- | --- | --- |
| `ardupilot_dir` | `~/ardupilot` | SITL 실행 파일이 빌드된 ArduPilot 저장소 |
| `gazebo_dir` | `~/gz_ws/src/ardupilot_gazebo` | 플러그인 빌드와 활주로 모델 위치 |
| `world` | `x650_runway.sdf` | Gazebo world |
| `vehicle_params` | [x650_pixhawk.param](../src/x650_bringup/param/x650_pixhawk.param) | 비행 거동 항목을 고를 실기 파라미터 |
| `sitl_workdir` | `~/ardupilot/sitl_x650_gazebo` | SITL이 학습·저장한 파라미터와 로그 위치. SITL 단독 실행과 분리한다. |
| `home` | `-35.363262,149.165237,584,0` | SITL 홈 위치 |
| `mavros_port` | `14555` | MAVROS UDP 포트 |
| `use_controller` | `true` | 속도 제어 노드 실행 |
| `use_joystick`, `rviz` | `false` | 조이스틱, RViz2 실행 |
| `use_sim_time` | `false` | `/clock` 브리지를 따로 실행한 구성에서만 `true` |

`sitl_workdir`의 `eeprom.bin`은 기본값보다 우선한다. 모델이나 `vehicle_params`를 바꾼 뒤 이전 학습값(`MOT_THST_HOVER` 등)을 버리려면 SITL을 끈 상태에서 이 파일을 지운다.

### 이륙

같은 시뮬레이션 도메인의 다른 터미널에서 연결 상태와 위치를 확인한 뒤 GUIDED 모드, 무장, 이륙을 요청한다. 무장 후 10초 안에 이륙하지 않으면 자동으로 해제되므로 무장 직후 이륙을 요청한다. [문제 해결](troubleshooting.md#이륙-요청이-성공했는데-기체가-뜨지-않고-무장이-해제된다)

```bash
source /opt/ros/humble/setup.bash
source ~/drone/install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=120
ros2 param get /mavros/setpoint_velocity mav_frame
ros2 topic echo /mavros/state --once
ros2 service call /mavros/set_mode mavros_msgs/srv/SetMode "{custom_mode: 'GUIDED'}"
ros2 service call /mavros/cmd/arming mavros_msgs/srv/CommandBool '{value: true}'
ros2 service call /mavros/cmd/takeoff mavros_msgs/srv/CommandTOL '{altitude: 3.0}'
```

이륙 후 DualSense의 L1을 누른 채 속도 목표를 입력한다. Gazebo 화면에서 기체가 보이지 않으면 Entity Tree의 `x650`을 더블클릭해 카메라를 옮긴다.

Jetson Orin에서 X650 world는 실제 시간의 약 0.9~1.0배로 동작했다. 물리 간격은 1 ms를 유지한다. [문제 해결](troubleshooting.md#gazebo에서-무장이-거부되고-기체가-지면에서-떨며-미끄러진다)
