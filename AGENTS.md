# 작업 진입점

Pixhawk 6X의 MAVROS 텔레메트리를 Jetson의 RViz2에 표시하는 ROS 2 Humble 워크스페이스다.

| 볼 것 | 경로 |
| --- | --- |
| 프로젝트 개요 | [README](README.md) |
| 설치와 실행 | [셋업](docs/setup.md) |
| 디렉터리 배치와 의존 방향 | [저장소 규칙](docs/rule.md) |
| 구독 토픽, 단위와 표시 조건 | [텔레메트리 계약](docs/telemetry.md) |
| MAVROS 발행 토픽과 메시지 타입 | [토픽 목록](docs/topic_list.md) |
| 실기 연결 | [robot.launch.py](src/drone_bringup/launch/robot.launch.py) |
| RViz2 모델 미리보기 | [display.launch.py](src/drone_bringup/launch/display.launch.py) |
| X650 기체 모델과 출처 | [drone_description](src/drone_description/README.md) |

패키지 구성이나 진입점을 수정하면 [셋업](docs/setup.md)의 빌드 명령과 launch 인자를 확인한다. 문서만 수정할 때는 상대 링크를 확인한다.
