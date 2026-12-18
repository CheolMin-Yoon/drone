# 텔레메트리 계약

Pixhawk가 보내는 MAVLink 데이터를 MAVROS가 ROS 토픽으로 발행한다. MAVROS 토픽은 [실기 launch](../src/x650_bringup/launch/robot.launch.py)가 지정한 `/mavros` 네임스페이스 아래에 있다. 아래는 상태 표시에서 사용하는 주요 입력이다.

| 토픽 | ROS 메시지 | 필드와 단위 |
| --- | --- | --- |
| `/mavros/state` | `mavros_msgs/msg/State` | `connected`, `mode`, `armed` |
| `/mavros/imu/data` | `sensor_msgs/msg/Imu` | 자세 quaternion `(x, y, z, w)` |
| `/mavros/battery` | `sensor_msgs/msg/BatteryState` | `voltage`(V) |

토픽별 발행자와 수신 확인은 [MAVROS 토픽 목록](topic_list.md)을 참고한다. [모델 미리보기](setup.md#x650-모델을-rviz2에서-표시)는 고정 자세의 URDF를 표시한다.
