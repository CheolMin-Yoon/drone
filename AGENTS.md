# 작업 진입점

Pixhawk 6X를 Jetson의 MAVROS로 연결해 기체 상태를 RViz2에 표시하는 ROS 2 Humble 워크스페이스다.

| 볼 것 | 경로 |
| --- | --- |
| 프로젝트 개요 | [README](README.md) |
| 설치와 실행 | [셋업](docs/setup.md) |
| 디렉터리 배치, 의존 방향, 이름 기준 | [저장소 규칙](docs/rule.md) |
| 구독 토픽, 단위와 표시 조건 | [텔레메트리 계약](docs/telemetry.md) |
| MAVROS 발행 토픽과 메시지 타입 | [토픽 목록](docs/topic_list.md) |
| 증상별 원인과 조치 | [문제 해결](docs/troubleshooting.md) |
| 실기 연결 | [robot.launch.py](src/x650_bringup/launch/robot.launch.py) |
| MAVROS 기본 설정 덮어쓰기 | [mavros.yaml](src/x650_bringup/param/mavros.yaml) |
| RViz2 모델 미리보기 | [display.launch.py](src/x650_bringup/launch/display.launch.py) |
| RViz2 위치·속도 표시 | [flight.rviz](src/x650_bringup/rviz/flight.rviz) |
| 상태 및 제어 노드 설계와 구현 순서 | [패키지 설계](docs/package_design.md) |
| MAVROS 상태 → `map` → `base_link` TF와 속도 마커 | [state_interface_node.py](src/x650_interface/scripts/state_interface_node.py) |
| ArduPilot SITL과 실기 launch 실행 | [sitl.launch.py](src/x650_sitl/launch/sitl.launch.py) |
| Gazebo와 ArduPilot JSON SITL 실행 | [gazebo.launch.py](src/x650_gazebo/launch/gazebo.launch.py) |
| 속도 목표 → MAVROS 제어 | [velocity_controller_node.py](src/x650_controller/scripts/velocity_controller_node.py) |
| 제어 주기, 만료 시간과 속도 제한 | [controller.yaml](src/x650_bringup/param/controller.yaml) |
| 조이스틱 입력 → 속도 목표 | [joystick_node.py](src/x650_controller/scripts/joystick_node.py) |
| 조이스틱 축과 버튼 설정 | [joy.yaml](src/x650_bringup/param/joy.yaml) |
| X650 기체 모델과 출처 | [x650_description](src/x650_description/README.md) |

패키지 구성이나 진입점을 수정하면 [셋업](docs/setup.md)의 빌드 명령과 launch 인자를 확인한다. 문서만 수정할 때는 상대 링크를 확인한다.

Python 코드를 수정하면 TurtleBot3 CI와 같은 ROS 표준 검사 `ament_flake8`로 확인한다. 기준은 한 줄 99자, 작은따옴표, ROS import 순서다. Ruff 포맷은 black 스타일로 다시 써서 이 기준과 달라지므로 쓰지 않는다.

```bash
source /opt/ros/humble/setup.bash
ament_flake8 src
```
