# 텔레메트리 계약

모니터가 사용하는 MAVROS 토픽과 표시 조건이다. 기본 네임스페이스는 이 Jetson의 MAVROS에 맞춰 루트(`/`)를 쓴다.

| 기본 토픽 | ROS 메시지 | 사용값 | 수신 후 유효 시간 |
| --- | --- | --- | --- |
| `/state` | `mavros_msgs/msg/State` | MAVLink 연결, 모드 이름, 무장 여부 | 4초 |
| `/imu/data` | `sensor_msgs/msg/Imu` | 자세 quaternion `(x, y, z, w)` | 2초 |
| `/battery` | `sensor_msgs/msg/BatteryState` | 배터리 전압(V) | 10초 |

모니터는 `/drone_monitor/markers`에 `visualization_msgs/msg/MarkerArray`를 발행한다. `drone_view`는 RViz2에서 자세를 표시하기 위한 프레임이다. 화살표는 원점에 고정하고 IMU 자세로 회전시킨다.

연결 상태와 유효한 자세가 모두 들어오면 화살표를 표시한다. 연결 상태가 유효할 때 모드와 무장 여부를 표시하고, 유효한 전압이 들어오면 수치를 표시한다. 수신 시간과 표시 조건의 기준은 [노드 구현](../src/drone_monitor/drone_monitor/monitor.py)이다.
