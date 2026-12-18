# 실기 연결

Jetson의 ROS 2 Humble에서 MAVROS를 실행하고, ArduPilot이 동작하는 Pixhawk 6X에 유선 UDP로 연결한다. 아래 주소와 인터페이스는 이 워크스페이스를 검증한 구성의 예다.

| 장치 | 주소 |
| --- | --- |
| Jetson 유선 포트 `enP8p1s0` | `192.168.144.15/24` |
| Pixhawk 6X | `192.168.144.14`, UDP `14550` |
| Jetson MAVROS 수신 포트 | UDP `14555` |

시뮬레이션 실행은 [시뮬레이션](simulation.md), RViz2 표시와 조종은 [운용](operation.md)에 있다.

## ROS 2 환경과 빌드

```bash
source /opt/ros/humble/setup.bash
ros2 pkg prefix mavros
ros2 pkg prefix rviz2
cd ~/drone
colcon build --symlink-install --packages-up-to x650_bringup
source install/setup.bash
```

MAVROS를 실행하는 터미널에서 지오이드 경로를 지정한다. 모델이 없다는 오류가 나면 [문제 해결](troubleshooting.md#mavros가-지오이드-파일을-읽지-못한다)을 따른다.

```bash
export GEOGRAPHICLIB_GEOID_PATH="$HOME/.local/share/GeographicLib/geoids"
```

## 유선 연결

이 Jetson에는 NetworkManager 프로필 `Pixhawk`가 저장돼 있다. 주소는 `192.168.144.15/24`이고 게이트웨이가 없으며 `never-default`라서 Wi-Fi 기본 경로를 바꾸지 않는다. 자동 연결은 꺼져 있어 부팅 후 직접 활성화한다. 데스크톱 로그인 세션 밖의 터미널에서는 권한이 없어 `sudo`가 필요하다. 다른 Jetson에서는 실제 유선 인터페이스와 주소에 맞는 프로필을 사용한다.

```bash
sudo nmcli connection up Pixhawk
ip -br addr show enP8p1s0
ping -c 3 192.168.144.14
```

## MAVROS 실행

실기 launch는 기체 모델과 상태 인터페이스를 실행하고 MAVROS를 `mavros` 네임스페이스로 실행한다. MAVROS에는 ArduPilot 기본 설정 `apm_pluginlists.yaml`, `apm_config.yaml`과 이 저장소의 [덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)을 차례로 적용한다. 지오이드 환경을 설정한 터미널에서 실행한다. MAVROS가 이미 실행 중이면 `use_mavros:=false`를 붙여 기존 MAVROS에 상태 인터페이스를 연결한다. 외부 MAVROS에도 주기 요청이 필요하면 `request_telemetry:=true`를 함께 지정한다. 외부 MAVROS는 `namespace:=mavros`로 실행한다.

```bash
ros2 launch x650_bringup robot.launch.py \
  fcu_url:=udp://192.168.144.15:14555@192.168.144.14:14550
```

기본 실행에서는 `telemetry_rates`가 Pixhawk 연결을 확인한 뒤 MAVROS를 통해 `ATTITUDE`와 `LOCAL_POSITION_NED`는 10 Hz, `SERVO_OUTPUT_RAW`는 5 Hz, `BATTERY_STATUS`는 1 Hz로 요청한다. 재연결하면 같은 요청을 다시 보낸다. 실제 ROS 토픽 주기는 Pixhawk가 데이터를 발행할 수 있는 상태에서 확인한다. [주기 설정](../src/x650_bringup/param/telemetry.yaml)

다른 터미널에서 상태를 확인한다. `connected: true`는 MAVROS가 FCU 하트비트를 수신했음을 나타낸다. 센서 데이터는 토픽별로 확인한다. 연결이 반복해서 끊기면 [문제 해결](troubleshooting.md#mavros-연결이-주기적으로-끊긴다)을 확인한다. 토픽 이름과 타입은 [인터페이스](interfaces.md)에 있다.

```bash
source /opt/ros/humble/setup.bash
ros2 topic info /mavros/state --no-daemon --verbose
ros2 topic echo /mavros/state --once
ros2 topic hz /mavros/imu/data
```

## 실기 파라미터 받기

[x650_pixhawk.param](../src/x650_bringup/param/x650_pixhawk.param)은 2026-12-18 Pixhawk 6X(ArduCopter 4.7.3)에서 받은 파라미터 1061개 전체다. [Gazebo 시뮬레이션](simulation.md#gazebo)은 이 파일에서 비행 거동 항목만 골라 SITL에 적용한다. [적용 기준](simulation_model.md#실기-파라미터)

Pixhawk는 UDP 14550에서 요청을 받아 응답한다. MAVROS를 끈 상태에서 ArduPilot 저장소의 pymavlink로 받는다. 정지 비행으로 `MOT_THST_HOVER`를 학습하거나 튜닝한 뒤 다시 받으면 시뮬레이션에도 반영된다.

```bash
PYTHONPATH=~/ardupilot/modules/mavlink python3 - <<'EOF'
import time
from pymavlink import mavutil
m = mavutil.mavlink_connection('udpout:192.168.144.14:14550', source_system=250)
m.mav.heartbeat_send(6, 8, 0, 0, 0)
m.wait_heartbeat(timeout=5)
m.param_fetch_all()
params, end = {}, time.monotonic() + 120
while time.monotonic() < end:
    msg = m.recv_match(type='PARAM_VALUE', blocking=True, timeout=3)
    if msg is None:
        break
    params[msg.param_id] = msg.param_value
    if len(params) >= msg.param_count:
        break
with open('src/x650_bringup/param/x650_pixhawk.param', 'w') as f:
    for name in sorted(params):
        value = params[name]
        f.write(f'{name},{int(value)}\n' if value == int(value) else f'{name},{value:.6g}\n')
print(len(params), 'params')
EOF
```

배터리 전압은 같은 연결에서 `SYS_STATUS`로 확인할 수 있다. 2026-12-18 측정값은 22.67 V(6S, 잔량 91 %)였다.
