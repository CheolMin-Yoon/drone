# X650 Pixhawk 6X ROS 2 워크스페이스

Jetson의 ROS 2 Humble에서 MAVROS로 Pixhawk 6X의 ArduPilot 텔레메트리를 읽고, RViz2에서 Holybro X650 프레임 모델을 확인한다. `x650_description`은 기체 모델을, `x650_bringup`은 실행 진입점을, `x650_teleop`은 듀얼센스 조종과 실기 상태 표시를 담는다. 패키지 구성은 ROBOTIS TurtleBot3를 따른다.

| 문서 | 담는 것 |
| --- | --- |
| [설치·실행](docs/setup.md) | 유선 연결, MAVROS, colcon 빌드, RViz2 실행 |
| [MAVROS 토픽 목록](docs/topic_list.md) | Jetson에서 확인한 발행 토픽과 메시지 타입 |
| [텔레메트리 계약](docs/telemetry.md) | 노드의 구독·발행 토픽, 단위와 표시 기준 |
| [저장소 규칙](docs/rule.md) | 배치, 의존 방향, ROS 2 패키지 책임 |
| [AGENTS](AGENTS.md) | 작업 진입점과 파일별 책임 |
