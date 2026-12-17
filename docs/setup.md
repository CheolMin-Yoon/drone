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

Sprayer 모델을 표시하려면 `ros-humble-joint-state-publisher`가 필요하다.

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

실기 launch는 기체 모델을 발행하고 MAVROS의 ArduPilot launch를 `mavros` 네임스페이스로 실행한다. 직접 실행할 경우 지오이드 환경을 설정한 터미널을 사용한다. MAVROS가 이미 실행 중이면 `use_mavros:=false`를 붙여 모델 발행만 시작한다. 이때 외부 MAVROS도 `namespace:=mavros`로 실행해야 노드가 토픽을 찾는다.

```bash
ros2 launch x650_bringup robot.launch.py \
  fcu_url:=udp://192.168.144.15:14555@192.168.144.14:14550
```

다른 터미널에서 ROS 환경을 불러오고 상태를 확인한다. MAVROS 토픽은 `/mavros` 아래에 있고 상태 토픽은 `/mavros/state`다. `connected: true`는 MAVROS가 FCU 하트비트를 수신했음을 나타낸다. 센서 데이터는 토픽별로 확인한다.

```bash
source /opt/ros/humble/setup.bash
ros2 topic info /mavros/state --no-daemon --verbose
ros2 topic echo /mavros/state --once
ros2 topic hz /mavros/imu/data
```

## X650 모델을 RViz2에서 표시

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch x650_bringup display.launch.py
```

[표시 launch](../src/x650_bringup/launch/display.launch.py)는 `robot_state_publisher`와 RViz2를 실행한다. 기본 모델은 Holybro CAD 기반 X650 프레임이다. 분사기가 장착된 모델은 `ros2 launch x650_bringup display.launch.py model:=sprayer`로 띄운다. RViz2의 고정 프레임은 `base_link`다.

## 듀얼센스 입력과 실기 텔레메트리 보기

듀얼센스를 Jetson USB에 연결하고 유선 `Pixhawk` 프로필을 활성화한다. 위 ROS 환경과 지오이드 경로를 설정한 터미널에서 실행한다.

```bash
ros2 run joy joy_enumerate_devices
ros2 launch x650_bringup teleop.launch.py
```

기본 실행은 미리보기다. RViz2에서 주황색 화살표는 기체 기준 속도 목표, 녹색 화살표는 Pixhawk가 추정한 이동 속도를 나타낸다. 기체 위치 추정이 들어오면 모델이 그 위치를 따라간다. 자세만 들어오는 경우 모델을 고정 원점에서 회전시킨다. 격자는 X650의 착륙 스키드 높이에 맞춘다.

RViz2의 `DualSense Guide`에서 사진과 버튼별 기능을 확인할 수 있다. 창 제목을 두 번 클릭하면 분리해 확대할 수 있다. 가이드는 원본 사진을 축소하고 버튼 기능을 덧붙였다. [가이드 이미지](../src/x650_teleop/rviz/dualsense_guide.png) · [사진 Chris Woodrich](https://commons.wikimedia.org/wiki/File:Playstation_5_DualSense_controller_in_Midnight_Black,_2026-02-07_(front).jpg) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

수동 모드에서는 보라색 화살표가 피치·롤·스로틀 입력을 보여 준다. 가드가 전송을 막는 동안에도 입력은 표시된다. 모터 위치의 막대는 Pixhawk 출력 명령 범위 `1000~2000`을 `0~100%`로 표시한다. `1000`은 회색이며, ESC 회전수는 별도의 RPM 피드백이 필요하다.

모터 출력 및 조종기 상태는 ROS 토픽으로 조회한다.

```bash
ros2 topic echo /mavros/rc/out
ros2 topic echo /velocity_status
```

| 듀얼센스 입력 | 속도 목표 (`GUIDED`) | 수동 입력 (`STABILIZE`) |
| --- | --- | --- |
| 오른쪽 스틱 | 기체 기준 전후·좌우 속도 | 피치·롤 |
| 왼쪽 스틱 상하 | 상승·하강 속도 | 중립에서 최저 스로틀, 위로 밀면 증가 |
| 왼쪽 스틱 좌우 | 기수 회전 속도 | 요 |
| 방향키 ↑ / ↓ | 이동과 상승·하강 감도 조절 | 피치·롤 감도 조절 |
| 방향키 ← / → | 기수 회전 감도 낮춤 / 높임 | 요 감도 낮춤 / 높임 |
| △ / □ | 정밀 모드 전환 / 기본 감도로 초기화 | 같은 기능 |
| × (누르는 동안) | 이동·회전 감도를 한 단계 높임 | 피치·롤과 요 감도를 한 단계 높임 |
| L1 | 누르는 동안 전송 허용 | — |
| ○ | 전송 취소 | 조종축 오버라이드 해제 |

감도는 25%, 50%, 75%, 100%의 네 단계이며 기본값은 50%다. 정밀 모드는 적용 중인 감도를 절반으로 낮춘다. `GUIDED`의 100% 한계는 수평 합성 1 m/s, 수직 0.4 m/s, 기수 회전 0.8 rad/s다. 수동 모드의 스로틀은 감도 버튼과 독립적이다.

`send_velocity:=true`로 실행하면 이미 무장된 `GUIDED` 기체에 속도 목표를 전달한다. 최신 로컬 위치와 조이스틱 입력이 필요하며, 이 조건을 충족한 뒤 L1을 놓았다가 눌러야 한다. 전송 중 L1을 놓거나 입력이 끊기면 연결된 `GUIDED` 기체에 영속도 목표를 보내고 전송을 중지한다. 모드 변경, 무장, 이륙은 조종자 작업이다.

실기로 수동 입력을 보내려면 `send_manual:=true`를 지정한다. `model:=sprayer`는 표시 모델 선택 옵션이다.

```bash
ros2 launch x650_bringup teleop.launch.py send_manual:=true model:=sprayer
```

사용자가 Pixhawk를 `STABILIZE`에서 무장한 뒤 두 스틱을 한 번 중앙에 두면 Mode 2 조종축을 전달한다. ○를 누르거나 `/joy` 메시지가 0.3초 동안 오지 않으면 조종축 오버라이드를 해제한다. 재개하려면 ○를 놓고 두 스틱을 다시 중앙에 둔다. 이후 동작은 기체의 RC 수신기와 ArduPilot 페일세이프 설정을 따른다. 두 전송 옵션은 한 번에 하나를 선택한다.

수동 입력에는 Pixhawk의 `MAV_GCS_SYSID`와 일치하는 MAVROS 송신 ID가 필요하다. 이 기체에서 읽은 값은 255이며, 수동 실행의 기본값으로 사용한다. 별도 설정의 기체는 `mavros_system_id:=<ID>`로 지정할 수 있다. 외부 MAVROS를 재사용할 때는 해당 MAVROS에 송신 ID를 설정한다. [ArduPilot RC 입력](https://ardupilot.org/dev/docs/mavlink-rcinput.html)

여러 게임패드가 있으면 검색 결과에 표시된 장치 번호를 `device_id:=0` 대신 전달한다. MAVROS를 별도로 실행 중이면 `use_mavros:=false`를 사용한다. 조이스틱 드라이버 `joy` 노드를 따로 실행 중이면 `use_joy:=false`를 사용한다. 기본 드라이버의 입력 갱신 설정은 [joy.yaml](../src/x650_bringup/param/joy.yaml)에 있다. RViz 없이 ROS 토픽만 확인할 때는 `rviz:=false`를 사용한다.
