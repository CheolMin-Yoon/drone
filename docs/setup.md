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

기존 MAVROS가 실행 중이라면 아래의 상태 확인으로 넘어간다. 직접 실행할 경우 지오이드 환경을 설정한 터미널을 사용한다.

```bash
ros2 launch mavros apm.launch \
  fcu_url:=udp://192.168.144.15:14555@192.168.144.14:14550
```

다른 터미널에서 ROS 환경을 불러오고 상태를 확인한다. 현재 구성의 상태 토픽은 `/state`다. `connected: true`는 MAVROS가 FCU 하트비트를 수신했음을 나타낸다. 센서 데이터는 토픽별로 확인한다.

```bash
source /opt/ros/humble/setup.bash
ros2 topic info /state --no-daemon --verbose
ros2 topic echo /state --once
ros2 topic hz /imu/data
```

## 모니터 빌드 및 실행

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch drone_monitor monitor.launch.py
```

MAVROS 토픽이 `/mavros/state`처럼 네임스페이스 아래에 있으면 모니터 launch에 `mavros_namespace:=/mavros`를 붙인다. GUI 없이 노드만 실행하려면 `rviz:=false`를 붙인다. [MAVROS 토픽 목록](topic_list.md)
