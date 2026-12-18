# 텔레메트리 계약

Pixhawk가 보내는 MAVLink 데이터를 MAVROS가 ROS 토픽으로 발행한다. MAVROS 토픽은 [실기 launch](../src/x650_bringup/launch/robot.launch.py)가 지정한 `/mavros` 네임스페이스 아래에 있다. 아래는 상태 표시에서 사용하는 주요 입력이다.

| 토픽 | ROS 메시지 | 필드와 단위 |
| --- | --- | --- |
| `/mavros/state` | `mavros_msgs/msg/State` | `connected`, `mode`, `armed` |
| `/mavros/imu/data` | `sensor_msgs/msg/Imu` | 자세 quaternion `(x, y, z, w)` |
| `/mavros/local_position/odom` | `nav_msgs/msg/Odometry` | `map` 기준 위치(m)·자세, `base_link` 기준 선속도(m/s) |
| `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | `base_link` 기준 목표 선속도(m/s), yaw 속도(rad/s) |
| `/mavros/battery` | `sensor_msgs/msg/BatteryState` | `voltage`(V) |

## RViz2 출력

| 출력 | 메시지 | 표시 조건 |
| --- | --- | --- |
| `/tf` | `tf2_msgs/msg/TFMessage` | 연결 상태와 최신 odom을 확인해 `map` → `base_link` 발행. odom이 없고 IMU가 유효하면 원점에서 자세를 표시한다. |
| `/velocity_markers` | `visualization_msgs/msg/MarkerArray` | `base_link` 기준 목표(주황), 실제(초록) 선속도 화살표 |

두 화살표의 길이는 속도 벡터 크기에 [telemetry.yaml](../src/x650_bringup/param/telemetry.yaml)의 `velocity_scale`(m / (m/s))을 곱한 값이다. 목표는 `cmd_timeout_sec` 이내의 `/cmd_vel`을 사용한다. 실제 속도는 `pose_timeout_sec` 이내의 프레임이 일치하는 odom에서 읽는다. 사용 가능한 TF가 없거나 각 입력이 만료되면 해당 화살표를 지운다. 영속도와 유효하지 않은 수치도 화살표를 지운다.

토픽별 발행자와 수신 확인은 [MAVROS 토픽 목록](topic_list.md)을 참고한다. [모델 미리보기](setup.md#x650-모델을-rviz2에서-표시)는 고정 자세의 URDF를 표시한다.
