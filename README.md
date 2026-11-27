# X650 Pixhawk 6X ROS 2 워크스페이스

Jetson의 ROS 2 Humble에서 MAVROS로 Pixhawk 6X의 ArduPilot 텔레메트리를 읽고 RViz2에 표시한다. 현재 패키지인 `drone_monitor`는 연결 상태, 비행 모드, 무장 상태, IMU 자세와 배터리 전압을 표시한다.

| 문서 | 담는 것 |
| --- | --- |
| [설치·실행](docs/setup.md) | 유선 연결, MAVROS, colcon 빌드, RViz2 실행 |
| [MAVROS 토픽 목록](docs/topic_list.md) | Jetson에서 확인한 발행 토픽과 메시지 타입 |
| [텔레메트리 계약](docs/telemetry.md) | 모니터의 구독·발행 인터페이스와 표시 기준 |
| [저장소 규칙](docs/rule.md) | 배치, 의존 방향, ROS 2 패키지 책임 |
| [AGENTS](AGENTS.md) | 작업 진입점과 파일별 책임 |
