# 텔레메트리 계약

Pixhawk가 보내는 MAVLink 데이터를 MAVROS가 ROS 토픽으로 발행한다. MAVROS 토픽은 [실기 launch](../src/x650_bringup/launch/robot.launch.py)가 지정한 `/mavros` 네임스페이스 아래에 있다. 아래는 상태 표시에서 사용하는 주요 입력이다.

| 토픽 | ROS 메시지 | 필드와 단위 |
| --- | --- | --- |
| `/mavros/state` | `mavros_msgs/msg/State` | `connected`, `mode`, `armed` |
| `/mavros/imu/data` | `sensor_msgs/msg/Imu` | 자세 quaternion `(x, y, z, w)` |
| `/mavros/battery` | `sensor_msgs/msg/BatteryState` | `voltage`(V) |

토픽별 발행자와 수신 확인은 [MAVROS 토픽 목록](topic_list.md)을 참고한다. [모델 미리보기](setup.md#x650-모델을-rviz2에서-표시)는 고정 자세의 URDF를 표시한다.

[듀얼센스 실행](setup.md#듀얼센스-입력과-실기-텔레메트리-보기)의 노드가 발행하는 토픽은 다음과 같다.

| 토픽 | ROS 메시지 | 발행 노드 | 내용과 단위 |
| --- | --- | --- | --- |
| `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | `teleop_joy` | `base_link` 기준 속도 목표, 선속도 m/s, 기수 회전 rad/s |
| `/pilot_request` | `mavros_msgs/msg/ManualControl` | `teleop_joy` | 수동 조종축, 전후·좌우·요 ±1000, 스로틀 0~1000 |
| `/velocity_status` | `std_msgs/msg/String` | `teleop_joy` | 전송 상태와 감도 |
| `/flight_view` | `visualization_msgs/msg/MarkerArray` | `flight_view` | 속도 화살표와 모터 출력 막대 |
| `/dualsense_guide` | `sensor_msgs/msg/Image` | `dualsense_guide` | RViz2용 버튼 안내 이미지, `rgb8`, Transient Local |

`teleop_joy`는 `/joy`를 `/cmd_vel`의 기체 기준 속도 목표로 변환한다. 전송을 활성화하고 조건을 충족하면 `/mavros/setpoint_raw/local`로 목표를 보내며, MAVROS가 기체 기준 좌표를 변환해 ArduPilot에 전달한다.

수동 전송 모드는 `/mavros/manual_control/send`에 전후·좌우·스로틀·요 조종축을 보낸다. MAVROS가 MAVLink `MANUAL_CONTROL`로 전달하며, ArduPilot의 `STABILIZE`가 조종축으로부터 모터 출력을 계산한다. 수동 전송 상태와 감도, 스로틀 입력은 `/velocity_status`에서 확인한다.

`flight_view`는 `/mavros/local_position/odom`의 기체 위치·자세·속도로 `map` → `base_link` TF를 발행한다. 로컬 위치가 없으면 `/mavros/imu/data`의 자세를 고정 원점에 표시한다. 모터 막대는 `/mavros/rc/out`의 채널 1~4에서 `1000~2000`을 출력 0~100%로 변환한다. 실제 회전수를 확인하려면 [ESC 텔레메트리](topic_list.md#주변-장치와-기타-출력)가 수신되어야 한다.
