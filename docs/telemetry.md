# 텔레메트리 계약

Pixhawk가 보내는 MAVLink 데이터를 MAVROS가 ROS 토픽으로 발행한다. 아래는 상태 표시에서 사용하는 주요 입력이다. 기본 이름은 이 Jetson의 루트 네임스페이스를 기준으로 쓴다.

| 토픽 | ROS 메시지 | 필드와 단위 |
| --- | --- | --- |
| `/state` | `mavros_msgs/msg/State` | `connected`, `mode`, `armed` |
| `/imu/data` | `sensor_msgs/msg/Imu` | 자세 quaternion `(x, y, z, w)` |
| `/battery` | `sensor_msgs/msg/BatteryState` | `voltage`(V) |

토픽별 발행자와 수신 확인은 [MAVROS 토픽 목록](topic_list.md)을 참고한다. [모델 미리보기](setup.md#x650-모델을-rviz2에서-표시)는 고정 자세의 URDF를 표시한다.

[듀얼센스 실행](setup.md#듀얼센스-입력과-실기-텔레메트리-보기)은 `/joy`를 `/drone/velocity_request`의 기체 기준 속도 목표로 변환한다. 선속도는 m/s, 기수 회전 속도는 rad/s다. 전송을 활성화하고 조건을 충족하면 `/setpoint_raw/local`로 목표를 보내며, MAVROS가 기체 기준 좌표를 변환해 ArduPilot에 전달한다.

수동 전송 모드는 `/manual_control/send`에 전후·좌우·스로틀·요 조종축을 보낸다. MAVROS가 MAVLink `MANUAL_CONTROL`로 전달하며, ArduPilot의 `STABILIZE`가 조종축으로부터 모터 출력을 계산한다. 수동 전송 상태와 감도, 스로틀 입력은 `/drone/velocity_status`에서 확인한다.

RViz2는 `/local_position/odom`의 기체 위치·자세·속도를 사용한다. 로컬 위치가 없으면 `/imu/data`의 자세를 고정 원점에 표시한다. `/rc/out`의 출력 채널 값은 비행 컨트롤러의 보고값이며, ESC가 측정한 RPM과는 별도다.
