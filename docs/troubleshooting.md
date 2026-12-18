# 문제 해결

증상별 원인, 확인 방법과 조치를 기록한다. 항목마다 확인한 환경과 날짜를 남긴다. 실행 절차는 [실기 연결](hardware.md), [시뮬레이션](simulation.md), [운용](operation.md)에, 토픽과 단위는 [인터페이스](interfaces.md)에 둔다.

## MAVROS가 지오이드 파일을 읽지 못한다

- **증상**: MAVROS 시작 시 GeographicLib가 `egm96-5.pgm`을 읽지 못한다는 오류를 낸다.
- **원인**: MAVROS가 고도 변환에 쓰는 지오이드 모델이 설치되지 않았거나 경로가 지정되지 않았다.
- **조치**: Jetson에 `geographiclib-get-geoids`가 설치돼 있으면 사용자 영역에 모델을 설치한다. 이미 설치된 경우 `export`만 실행한다. MAVROS를 실행하는 터미널마다 경로를 지정한다.

```bash
geographiclib-get-geoids -p "$HOME/.local/share/GeographicLib" egm96-5
export GEOGRAPHICLIB_GEOID_PATH="$HOME/.local/share/GeographicLib/geoids"
```

## MAVROS 연결이 주기적으로 끊긴다

- **증상**: 연결 후 약 20초마다 `CON: Lost connection, HEARTBEAT timed out`이 나오고 수 초 뒤 다시 연결된다. 같은 구간에 `TM: RTT too high for timesync: 5500 ms`가 연속으로 나오고 `VER`, `HP`, `WP`, `CMD 511` 요청이 시간 초과된다. `telemetry_rates`가 `Pixhawk rejected message`를 출력할 수 있다.
- **원인**: 연결 직후 MAVROS가 버전, 홈 위치, 미션, 파라미터 응답을 기다리는 동안 하트비트를 처리하지 못한다. 지연이 하트비트 만료 시간 `conn_timeout`(기본 10초)을 넘으면 연결을 끊고, 재연결할 때 같은 요청을 다시 보내 끊김이 반복된다. MAVROS의 동작 문제로 보이며 상위 이슈는 확인하지 못했다.
- **확인**: 기체와 MAVROS 라우터는 정상이다. MAVROS가 끊긴 구간에도 SITL의 다른 시리얼 포트와 MAVROS 내부 토픽 `/uas1/mavlink_source`에는 하트비트가 1초 간격으로 들어온다. TCP와 UDP 연결, `telemetry_rates` 비활성화, 미션 플러그인 비활성화, SITL `SERIAL0_BAUD 921`로는 해결되지 않았다.
- **조치**: 하트비트 만료 시간을 30초로 늘린다. [MAVROS 덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)이 `/**/sys`의 `conn_timeout`을 지정하고, 실기 launch가 MAVROS 기본 설정 `apm_config.yaml` 뒤에 이 파일을 불러온다. `apm_config.yaml`이 `/**/sys`에 10초를 직접 지정하므로 launch의 전역 파라미터로는 바뀌지 않는다. 적용 후 첫 파라미터 수신이 끝날 때까지 끊기지 않았고, 이후 끊김과 timesync 지연이 다시 나타나지 않았다. `telemetry_rates`의 주기 요청도 거부 없이 적용됐다. 실행 중에는 다음 명령으로 확인한다.

```bash
ros2 param get /mavros/sys conn_timeout
```

2026-12-18 Jetson의 ArduCopter 4.7.3 SITL, MAVROS 2.17.0에서 확인했다.

## IMU와 배터리 토픽이 들어오지 않는다

- **증상**: `/mavros/state`는 들어오지만 `/mavros/imu/data`와 `/mavros/battery`가 들어오지 않는다. 2026-11-27 실기 확인에서 같은 조회 구간에 두 토픽이 들어오지 않았다.
- **원인**: Pixhawk가 해당 MAVLink 메시지를 발행하지 않거나, MAVROS 연결이 반복해서 끊겨 메시지를 처리하지 못한다.
- **확인**: `ros2 topic hz /mavros/imu/data`로 주기를 확인한다. MAVROS 로그에 하트비트 만료가 반복되면 [연결 끊김](#mavros-연결이-주기적으로-끊긴다)을 먼저 해결한다. `telemetry_rates`의 `Pixhawk rejected message` 경고가 연결 끊김 구간에만 나오는지 확인한다.
- **조치**: 실기 launch의 `telemetry_rates`가 `ATTITUDE`, `LOCAL_POSITION_NED`, `SERVO_OUTPUT_RAW`, `BATTERY_STATUS` 주기를 요청한다. [주기 설정](../src/x650_bringup/param/telemetry.yaml)

## 제어 노드가 속도 명령을 보내지 않는다

- **증상**: `velocity_controller_node`가 실행 중인데 `/mavros/setpoint_velocity/cmd_vel`을 발행하지 않는다.
- **원인**: 제어 노드는 `/mavros/setpoint_velocity`의 `mav_frame`이 `BODY_NED`일 때만 속도 목표를 전달한다. MAVROS 기본 설정 `apm_config.yaml`의 값은 `LOCAL_NED`이고, `ros2 param set`으로 바꾼 값은 MAVROS 재시작 후 기본값으로 돌아간다.
- **조치**: 실기 launch는 [MAVROS 덮어쓰기 설정](../src/x650_bringup/param/mavros.yaml)으로 `BODY_NED`를 지정한다. MAVROS를 실기 launch 밖에서 실행했다면 값을 확인하고 직접 설정한다. 연결, armed, `GUIDED` 모드와 최신 odom 조건도 확인한다. [속도 제어](operation.md#속도-제어)

```bash
ros2 param get /mavros/setpoint_velocity mav_frame
ros2 param set /mavros/setpoint_velocity mav_frame BODY_NED
```

2026-12-18 SITL에서 `mavros.yaml`만으로 `BODY_NED`가 적용되고 별도 설정 없이 속도 명령이 전달되는 것을 확인했다.

## 이륙 요청이 성공했는데 기체가 뜨지 않고 무장이 해제된다

- **증상**: GUIDED 모드에서 `/mavros/cmd/arming`과 `/mavros/cmd/takeoff`가 모두 `success=True`인데 고도가 오르지 않고, 무장 약 10초 뒤 `FCU: Disarming motors`가 찍힌다.
- **원인**: ArduCopter는 무장 후 이륙하지 않은 채 `DISARM_DELAY`(기본 10초)가 지나면 자동으로 무장을 해제한다. Jetson에서 `ros2 service call`은 실행마다 몇 초씩 걸려, 무장과 이륙을 따로 호출하면 이륙 요청이 이 시간의 끝에 도착했다. 이륙 요청이 수락됐는데도 뜨지 않은 정확한 이유는 확인하지 못했다.
- **확인**: `/cmd_vel`과 `/mavros/setpoint_velocity/cmd_vel`에 발행이 없어 다른 속도 명령이 이륙을 덮어쓰지 않았다.
- **조치**: 무장이 확인되면 바로 이륙을 요청한다. 한 프로세스에서 두 서비스를 이어 호출하면 무장 1초 뒤 이륙해 3 m에 도달했다.

2026-12-18 ArduCopter 4.7.3 SITL, MAVROS 2.17.0에서 확인했다.

## Gazebo에서 무장이 거부되고 기체가 지면에서 떨며 미끄러진다

- **증상**: Gazebo 물리 간격을 1 ms보다 크게 하면 `PreArm: Gyro 0 rate 400Hz < loop rate*1.8 720Hz`로 무장이 거부되고, 착륙 상태의 기체가 지면에서 떨며 한 방향으로 미끄러지고 기울어진다.
- **원인**: Gazebo IMU는 물리 간격마다 갱신되므로 2.5 ms에서는 400 Hz가 된다. ArduCopter는 자이로 갱신이 제어 주기(`SCHED_LOOP_RATE` 400 Hz)의 1.8배 이상이어야 무장을 허용한다. 물리 간격이 크면 지면 접촉 계산도 불안정해진다.
- **확인**: 1 ms에서 착륙 상태 30초 동안 odom 위치 변화가 없고 roll·pitch가 0°다.
- **조치**: 물리 간격은 world의 1 ms를 유지한다. Jetson에서 실시간보다 느리면 Gazebo 화면이나 카메라 센서를 줄인다. ArduPilot은 Gazebo와 lock-step으로 동작하므로 느려도 비행 거동은 유지된다.

2026-12-18 Gazebo Harmonic 8.16, ArduCopter 4.7.3 JSON SITL, Jetson Orin에서 확인했다.

## RViz2에서 프로펠러 원판이 검게 보인다

- **증상**: URDF에서 색을 지정한 프로펠러 회전면 원판이 RViz2에서 검게 보이며, 색과 투명도를 바꿔도 달라지지 않는다.
- **원인**: 원판을 프레임 메시와 같은 `base_link`의 시각 형상으로 두면 RViz2가 원판의 재질 색을 적용하지 않았다. 원판을 두껍게 해도 색은 적용되지 않았다.
- **조치**: 원판을 각 `motor_N` 링크의 시각 형상으로 옮긴다. 현재 [X650 URDF](../src/x650_description/urdf/x650.urdf)에 반영돼 있다.

2026-12-18 Jetson의 RViz2(Humble)에서 확인했다.

## RViz2에서 기체가 바닥 격자에 파고든다

- **증상**: 착륙 상태에서 RViz2의 착륙 스키드와 다리가 격자 아래로 내려가 보인다.
- **원인**: `base_link` 원점은 비행 컨트롤러 높이에 있고 착륙 스키드 바닥은 그보다 0.283 m 아래에 있다. 착륙 상태의 odom 고도 0은 `base_link` 원점 높이이므로 `map` z = 0의 격자보다 스키드가 낮다.
- **확인**: [프레임 메시](../src/x650_description/meshes/)의 최저 z가 −0.283 m다.
- **조치**: [flight.rviz](../src/x650_bringup/rviz/flight.rviz)의 격자 `Offset`을 z = −0.283 m로 둔다. 기체 위치와 URDF는 바꾸지 않는다. 실기에서는 기압계 오차로 착륙 고도가 몇 cm 흔들려 스키드가 격자에 조금 묻히거나 뜰 수 있다.

2026-12-18 ArduCopter 4.7.3 SITL과 Jetson의 RViz2(Humble)에서 확인했다.

## robot_state_publisher가 루트 링크 관성 경고를 낸다

- **증상**: `kdl_parser`가 `The root link base_link has an inertia specified in the URDF, but KDL does not support a root link with an inertia`를 출력한다.
- **원인**: KDL은 루트 링크의 관성을 지원하지 않는다.
- **조치**: 질량·관성을 `base_link`에 고정한 자식 링크 `base_inertia`에 둔다. 현재 [X650 URDF](../src/x650_description/urdf/x650.urdf)에 반영돼 있다.
