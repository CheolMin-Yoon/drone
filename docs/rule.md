# 저장소 규칙

## 배치와 의존 방향

| 경로 | 담는 것 |
| --- | --- |
| [src/x650_description/](../src/x650_description/) | X650 URDF, 메시, 모델 미리보기용 RViz 설정 |
| [src/x650_bringup/](../src/x650_bringup/) | 실기, 모델 발행, RViz2 미리보기와 듀얼센스 launch |
| [src/x650_teleop/](../src/x650_teleop/) | 듀얼센스 조종 노드, 실기 RViz2 표시 노드와 그 RViz 설정 |
| [docs/](.) | 연결 절차, 토픽 목록, 입력 계약, 저장소 규칙 |
| `build/`, `install/`, `log/` | 로컬 colcon 산출물 |

ROS 2 패키지는 `src/` 아래에 두고 `package.xml`에 필요한 의존성을 명시한다. colcon 산출물은 [.gitignore](../.gitignore)로 제외한다.

`x650_bringup`은 `x650_description`의 모델과 `x650_teleop`의 노드를 조합한다. 실기 launch는 MAVROS와 기체 모델 발행을, 미리보기 launch는 기체 모델 발행과 RViz2를, 듀얼센스 launch는 실기 launch와 조종·표시 노드를 조합한다.

## 이름 기준

패키지, launch, 실행 파일과 노드 이름은 ROBOTIS TurtleBot3 Humble을 따른다. 드론 토픽, 좌표계와 launch 인자는 MAVROS 문서와 ArduPilot ROS 2를 따른다. 대응하는 원본이 없는 이름은 기존 이름을 유지한다.

| 이 저장소 | 기준 | 원본 |
| --- | --- | --- |
| `x650_description`, `x650_bringup`, `x650_teleop` | 기체 이름 접두어와 역할 접미어 | [TurtleBot3](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble), [REP-144](https://ros.org/reps/rep-0144.html) |
| `robot.launch.py`, `x650_state_publisher.launch.py` | 실기 launch와 모델 발행 launch | [turtlebot3_bringup/launch](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble/turtlebot3_bringup/launch) |
| `display.launch.py` | URDF 미리보기 launch | [urdf_tutorial](https://github.com/ros/urdf_tutorial/tree/ros2/launch) |
| `x650_teleop/script/teleop_joy.py` | ament_python 모듈, `setup.py`의 실행 등록, 실행 파일과 같은 노드 이름 | [turtlebot3_teleop](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble/turtlebot3_teleop) |
| `/cmd_vel` | `base_link` 기준 `TwistStamped` 속도 목표 | TurtleBot3 조종 출력, [ArduPilot `/ap/cmd_vel`](https://github.com/ArduPilot/ardupilot/blob/master/libraries/AP_DDS/README.md) |
| `/mavros/...` | MAVROS 토픽 네임스페이스 | [MAVROS 노드 문서](https://github.com/mavlink/mavros/blob/ros2/docs/nodes.md) |
| `map` → `base_link` | 고정 좌표계와 기체 좌표계 | [MAVROS 노드 문서](https://github.com/mavlink/mavros/blob/ros2/docs/nodes.md)의 기본 frame id |
| `use_mavros`, `use_joy`, `rviz` | 하위 실행을 켜는 launch 인자 | ArduPilot [`use_dds_agent`](https://github.com/ArduPilot/ardupilot_gz/blob/main/ardupilot_gz_bringup/launch/robots/iris.launch.py), [`rviz`](https://github.com/ArduPilot/ardupilot_ros/blob/humble/ardupilot_cartographer/launch/navigation.launch.py) |

노드는 자기 토픽을 상대 이름으로, MAVROS 토픽을 `mavros/` 아래 상대 이름으로 쓴다. 원본에 대응이 없는 `flight_view`, `pilot_request`, `velocity_status`와 `teleop.launch.py`는 기존 이름을 유지한다.

## 패키지 추가 기준

실기 실행에 공유할 YAML 설정이 생기면 TurtleBot3 bringup처럼 `x650_bringup/param/`에 둔다. `x650_example`은 독립 실행 예제가 생겼을 때 패키지로 구성한다.

## 문서

README는 프로젝트 소개와 문서 진입점, AGENTS는 파일별 책임, setup은 실행 절차를 맡는다. 토픽 목록은 ROS 그래프에서 확인한 발행 토픽과 타입을, 텔레메트리 계약은 노드가 읽고 쓰는 토픽의 필드와 단위를 설명한다. [skills 문서 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/documents.md) · [skills 코드 문체](https://github.com/CheolMin-Yoon/skills/blob/main/docs/style.md)
