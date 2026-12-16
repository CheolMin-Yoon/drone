# 작업 진입점

Pixhawk 6X를 Jetson의 MAVROS로 연결해 듀얼센스로 조종하고 RViz2에 표시하는 ROS 2 Humble 워크스페이스다.

| 볼 것 | 경로 |
| --- | --- |
| 프로젝트 개요 | [README](README.md) |
| 설치와 실행 | [셋업](docs/setup.md) |
| 디렉터리 배치, 의존 방향, 이름 기준 | [저장소 규칙](docs/rule.md) |
| 구독 토픽, 단위와 표시 조건 | [텔레메트리 계약](docs/telemetry.md) |
| MAVROS 발행 토픽과 메시지 타입 | [토픽 목록](docs/topic_list.md) |
| 실기 연결 | [robot.launch.py](src/x650_bringup/launch/robot.launch.py) |
| RViz2 모델 미리보기 | [display.launch.py](src/x650_bringup/launch/display.launch.py) |
| 듀얼센스 조종과 실기 표시 | [teleop.launch.py](src/x650_bringup/launch/teleop.launch.py) |
| 듀얼센스 입력 → 속도 목표·수동 조종축, 전송 조건 | [teleop_joy.py](src/x650_teleop/x650_teleop/script/teleop_joy.py) |
| 실기 TF, 속도 화살표, 모터 출력 막대 | [flight_view.py](src/x650_teleop/x650_teleop/script/flight_view.py) |
| X650 기체 모델과 출처 | [x650_description](src/x650_description/README.md) |

패키지 구성이나 진입점을 수정하면 [셋업](docs/setup.md)의 빌드 명령과 launch 인자를 확인한다. 문서만 수정할 때는 상대 링크를 확인한다.

Python 코드를 수정하면 TurtleBot3 CI와 같은 ROS 표준 검사 `ament_flake8`로 확인한다. 기준은 한 줄 99자, 작은따옴표, ROS import 순서다. Ruff 포맷은 black 스타일로 다시 써서 이 기준과 달라지므로 쓰지 않는다.

```bash
source /opt/ros/humble/setup.bash
ament_flake8 src
```
