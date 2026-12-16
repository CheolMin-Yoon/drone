# MAVROS 토픽 목록

2026-11-27 Jetson의 ROS 2 Humble에서 ArduPilot용 MAVROS를 루트 네임스페이스로 실행해 확인한 발행 토픽 89개다. 지금의 [실기 launch](../src/x650_bringup/launch/robot.launch.py)는 MAVROS를 `mavros` 네임스페이스로 실행하므로, 실제 이름은 아래 이름 앞에 `/mavros`가 붙는다.

ROS 그래프에서 발행자가 발견된 목록이다. 실제 메시지 수신은 Pixhawk가 보내는 MAVLink 메시지와 스트림 설정, 장착된 센서에 따라 달라진다. 현장 확인에서 모니터 입력 세 가지를 구독해 `/state` 메시지를 받았으며, 같은 조회 구간에 `/imu/data`와 `/battery` 메시지는 들어오지 않았다.

명령 입력 전용 토픽, ROS 공통 관리·TF 토픽, RViz 자체 출력과 MAVROS 내부 `/uas1/mavlink_*` 라우팅 채널은 이 목록의 범위에서 제외했다. 모니터가 사용하는 메시지 필드와 시간 기준은 [텔레메트리 계약](telemetry.md)에 있다.

## 기체 상태와 진단

| 토픽 | 메시지 타입 |
| --- | --- |
| `/battery` | `sensor_msgs/msg/BatteryState` |
| `/diagnostics` | `diagnostic_msgs/msg/DiagnosticArray` |
| `/estimator_status` | `mavros_msgs/msg/EstimatorStatus` |
| `/extended_state` | `mavros_msgs/msg/ExtendedState` |
| `/param/event` | `mavros_msgs/msg/ParamEvent` |
| `/state` | `mavros_msgs/msg/State` |
| `/status_event` | `mavros_msgs/msg/StatusEvent` |
| `/statustext/recv` | `mavros_msgs/msg/StatusText` |
| `/sys_status` | `mavros_msgs/msg/SysStatus` |
| `/time_reference` | `sensor_msgs/msg/TimeReference` |
| `/timesync_status` | `mavros_msgs/msg/TimesyncStatus` |
| `/vfr_hud` | `mavros_msgs/msg/VfrHud` |

## 자세와 센서

| 토픽 | 메시지 타입 |
| --- | --- |
| `/imu/data` | `sensor_msgs/msg/Imu` |
| `/imu/data_raw` | `sensor_msgs/msg/Imu` |
| `/imu/diff_pressure` | `sensor_msgs/msg/FluidPressure` |
| `/imu/euler` | `geometry_msgs/msg/Vector3Stamped` |
| `/imu/mag` | `sensor_msgs/msg/MagneticField` |
| `/imu/static_pressure` | `sensor_msgs/msg/FluidPressure` |
| `/imu/temperature_baro` | `sensor_msgs/msg/Temperature` |
| `/imu/temperature_imu` | `sensor_msgs/msg/Temperature` |
| `/mag_calibration/report` | `mavros_msgs/msg/MagnetometerReporter` |
| `/mag_calibration/status` | `std_msgs/msg/UInt8` |
| `/optical_flow/ground_distance` | `sensor_msgs/msg/Range` |
| `/optical_flow/raw/optical_flow` | `mavros_msgs/msg/OpticalFlow` |
| `/rangefinder/rangefinder` | `sensor_msgs/msg/Range` |
| `/rangefinder_pub` | `sensor_msgs/msg/Range` |
| `/wind_estimation` | `geometry_msgs/msg/TwistWithCovarianceStamped` |

## 위치와 속도

| 토픽 | 메시지 타입 |
| --- | --- |
| `/global_position/compass_hdg` | `std_msgs/msg/Float64` |
| `/global_position/global` | `sensor_msgs/msg/NavSatFix` |
| `/global_position/gp_lp_offset` | `geometry_msgs/msg/PoseStamped` |
| `/global_position/gp_origin` | `geographic_msgs/msg/GeoPointStamped` |
| `/global_position/local` | `nav_msgs/msg/Odometry` |
| `/global_position/raw/fix` | `sensor_msgs/msg/NavSatFix` |
| `/global_position/raw/gps_vel` | `geometry_msgs/msg/TwistStamped` |
| `/global_position/raw/satellites` | `std_msgs/msg/UInt32` |
| `/global_position/rel_alt` | `std_msgs/msg/Float64` |
| `/gps_rtk/rtk_baseline` | `mavros_msgs/msg/RTKBaseline` |
| `/gpsstatus/gps1/raw` | `mavros_msgs/msg/GPSRAW` |
| `/gpsstatus/gps1/rtk` | `mavros_msgs/msg/GPSRTK` |
| `/gpsstatus/gps2/raw` | `mavros_msgs/msg/GPSRAW` |
| `/gpsstatus/gps2/rtk` | `mavros_msgs/msg/GPSRTK` |
| `/home_position/home` | `mavros_msgs/msg/HomePosition` |
| `/local_position/accel` | `geometry_msgs/msg/AccelWithCovarianceStamped` |
| `/local_position/odom` | `nav_msgs/msg/Odometry` |
| `/local_position/pose` | `geometry_msgs/msg/PoseStamped` |
| `/local_position/pose_cov` | `geometry_msgs/msg/PoseWithCovarianceStamped` |
| `/local_position/velocity_body` | `geometry_msgs/msg/TwistStamped` |
| `/local_position/velocity_body_cov` | `geometry_msgs/msg/TwistWithCovarianceStamped` |
| `/local_position/velocity_local` | `geometry_msgs/msg/TwistStamped` |
| `/odometry/in` | `nav_msgs/msg/Odometry` |

## 조종 입력과 목표 상태

| 토픽 | 메시지 타입 |
| --- | --- |
| `/esc_status/info` | `mavros_msgs/msg/ESCInfo` |
| `/esc_status/status` | `mavros_msgs/msg/ESCStatus` |
| `/esc_telemetry/telemetry` | `mavros_msgs/msg/ESCTelemetry` |
| `/manual_control/control` | `mavros_msgs/msg/ManualControl` |
| `/nav_controller_output/output` | `mavros_msgs/msg/NavControllerOutput` |
| `/radio_status` | `mavros_msgs/msg/RadioStatus` |
| `/rc/in` | `mavros_msgs/msg/RCIn` |
| `/rc/out` | `mavros_msgs/msg/RCOut` |
| `/setpoint_raw/target_attitude` | `mavros_msgs/msg/AttitudeTarget` |
| `/setpoint_raw/target_global` | `mavros_msgs/msg/GlobalPositionTarget` |
| `/setpoint_raw/target_local` | `mavros_msgs/msg/PositionTarget` |
| `/setpoint_trajectory/desired` | `nav_msgs/msg/Path` |
| `/trajectory/desired` | `mavros_msgs/msg/Trajectory` |

## 미션과 지형

| 토픽 | 메시지 타입 |
| --- | --- |
| `/geofence/fences` | `mavros_msgs/msg/WaypointList` |
| `/landing_target/lt_marker` | `geometry_msgs/msg/Vector3Stamped` |
| `/landing_target/pose_in` | `geometry_msgs/msg/PoseStamped` |
| `/mission/reached` | `mavros_msgs/msg/WaypointReached` |
| `/mission/waypoints` | `mavros_msgs/msg/WaypointList` |
| `/rallypoint/rallypoints` | `mavros_msgs/msg/WaypointList` |
| `/terrain/report` | `mavros_msgs/msg/TerrainReport` |
| `/terrain/request` | `mavros_msgs/msg/TerrainRequest` |

## 주변 장치와 기타 출력

| 토픽 | 메시지 타입 |
| --- | --- |
| `/adsb/transceiver_health` | `mavros_msgs/msg/ADSBTransceiverHealthReport` |
| `/adsb/vehicle` | `mavros_msgs/msg/ADSBVehicle` |
| `/cam_imu_sync/cam_imu_stamp` | `mavros_msgs/msg/CamIMUStamp` |
| `/camera/image_captured` | `mavros_msgs/msg/CameraImageCaptured` |
| `/gimbal_control/device/attitude_status` | `mavros_msgs/msg/GimbalDeviceAttitudeStatus` |
| `/gimbal_control/device/info` | `mavros_msgs/msg/GimbalDeviceInformation` |
| `/gimbal_control/manager/info` | `mavros_msgs/msg/GimbalManagerInformation` |
| `/gimbal_control/manager/status` | `mavros_msgs/msg/GimbalManagerStatus` |
| `/log_transfer/raw/log_data` | `mavros_msgs/msg/LogData` |
| `/log_transfer/raw/log_entry` | `mavros_msgs/msg/LogEntry` |
| `/mount_control/orientation` | `geometry_msgs/msg/Quaternion` |
| `/mount_control/status` | `geometry_msgs/msg/Vector3Stamped` |
| `/sim_state/acceleration` | `geometry_msgs/msg/Vector3Stamped` |
| `/sim_state/attitude` | `sensor_msgs/msg/Imu` |
| `/sim_state/global_position` | `sensor_msgs/msg/NavSatFix` |
| `/sim_state/velocity_body` | `geometry_msgs/msg/TwistStamped` |
| `/sim_state/velocity_local` | `geometry_msgs/msg/TwistStamped` |
| `/tunnel/out` | `mavros_msgs/msg/Tunnel` |

## Jetson에서 확인

```bash
ros2 topic info /mavros/state --no-daemon --verbose
ros2 topic echo /mavros/state --once
ros2 topic hz /mavros/imu/data
```
