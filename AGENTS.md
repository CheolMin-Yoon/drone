# 작업 진입점

Pixhawk 6X를 Jetson의 MAVROS로 연결해 기체 상태를 RViz2에 표시하는 ROS 2 Humble 워크스페이스다.

| 볼 것 | 경로 |
| --- | --- |
| 프로젝트 개요 | [README](README.md) |
| 실기 연결과 빌드 | [실기 연결](docs/hardware.md) |
| SITL·Gazebo 설치와 실행 | [시뮬레이션](docs/simulation.md) |
| Gazebo 모델 수치와 근거 | [시뮬레이션 모델](docs/simulation_model.md) |
| RViz2, 속도 제어, 조이스틱 사용 | [운용](docs/operation.md) |
| 패키지 배치, 의존 방향, 노드 설계 | [구조](docs/architecture.md) |
| 노드 입출력 토픽과 MAVROS 발행 토픽 | [인터페이스](docs/interfaces.md) |
| 이름, 패키지 추가, 문서 기준 | [규칙](docs/conventions.md) |
| 증상별 원인과 조치 | [문제 해결](docs/troubleshooting.md) |
| 실기 연결 | [robot.launch.py](src/x650_bringup/launch/robot.launch.py) |
| MAVROS 기본 설정 덮어쓰기 | [mavros.yaml](src/x650_bringup/param/mavros.yaml) |
| 실기 Pixhawk 파라미터 전체 (ArduCopter 4.7.3, 2026-12-18) | [x650_pixhawk.param](src/x650_bringup/param/x650_pixhawk.param) |
| RViz2 모델 미리보기 | [display.launch.py](src/x650_bringup/launch/display.launch.py) |
| RViz2 위치·속도 표시 | [flight.rviz](src/x650_bringup/rviz/flight.rviz) |
| MAVROS 상태 → `map` → `base_link` TF와 속도 마커 | [state_interface_node.py](src/x650_interface/scripts/state_interface_node.py) |
| ArduPilot SITL과 실기 launch 실행 | [sitl.launch.py](src/x650_sitl/launch/sitl.launch.py) |
| Gazebo와 ArduPilot JSON SITL 실행 | [gazebo.launch.py](src/x650_gazebo/launch/gazebo.launch.py) |
| Gazebo X650 모델과 활주로 world | [model.sdf](src/x650_gazebo/models/x650/model.sdf), [x650_runway.sdf](src/x650_gazebo/worlds/x650_runway.sdf) |
| 속도 목표 → MAVROS 제어 | [velocity_controller_node.py](src/x650_controller/scripts/velocity_controller_node.py) |
| 제어 주기, 만료 시간과 속도 제한 | [controller.yaml](src/x650_bringup/param/controller.yaml) |
| 조이스틱 입력 → 속도 목표 | [joystick_node.py](src/x650_controller/scripts/joystick_node.py) |
| 조이스틱 축과 버튼 설정 | [joy.yaml](src/x650_bringup/param/joy.yaml) |
| X650 기체 모델과 출처 | [x650_description](src/x650_description/README.md) |

패키지 구성이나 진입점을 수정하면 [실기 연결](docs/hardware.md)과 [시뮬레이션](docs/simulation.md)의 빌드 명령과 launch 인자를 확인한다. Gazebo 모델 수치를 바꾸면 [시뮬레이션 모델](docs/simulation_model.md)의 근거와 검증 결과도 고친다. 문서만 수정할 때는 상대 링크를 확인한다.

Python 코드를 수정하면 TurtleBot3 CI와 같은 ROS 표준 검사 `ament_flake8`로 확인한다. 기준은 한 줄 99자, 작은따옴표, ROS import 순서다. Ruff 포맷은 black 스타일로 다시 써서 이 기준과 달라지므로 쓰지 않는다.

```bash
source /opt/ros/humble/setup.bash
ament_flake8 src
```
