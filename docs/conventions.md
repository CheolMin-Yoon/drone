# 규칙

이름, 패키지 추가와 문서 작성 기준이다. 패키지 배치와 의존 방향은 [구조](architecture.md)에 있다.

## 이름 기준

패키지, launch, 실행 파일과 노드 이름은 ROBOTIS TurtleBot3 Humble을 따른다. 드론 토픽, 좌표계와 launch 인자는 MAVROS 문서와 ArduPilot ROS 2를 따른다. 대응하는 원본이 없는 이름은 기존 이름을 유지한다.

| 이 저장소 | 기준 | 원본 |
| --- | --- | --- |
| `x650_description`, `x650_bringup`, `x650_interface`, `x650_controller` | 기체 이름 접두어와 역할 접미어 | [TurtleBot3](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble), [REP-144](https://ros.org/reps/rep-0144.html) |
| `x650_sitl`, `sitl.launch.py` | ArduPilot SITL 실행 패키지와 launch | [ardupilot_sitl](https://github.com/ArduPilot/ardupilot/tree/master/Tools/ros2/ardupilot_sitl) |
| `x650_gazebo`, `gazebo.launch.py`, `gazebo-x650.parm` | 물리 엔진 이름 패키지와 Gazebo용 SITL 파라미터 | [turtlebot3_gazebo](https://github.com/ROBOTIS-GIT/turtlebot3_simulations/tree/humble/turtlebot3_gazebo), ArduPilot `gazebo-iris.parm` |
| `robot.launch.py`, `x650_state_publisher.launch.py` | 실기 launch와 모델 발행 launch | [turtlebot3_bringup/launch](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble/turtlebot3_bringup/launch) |
| `display.launch.py` | URDF 미리보기 launch | [urdf_tutorial](https://github.com/ros/urdf_tutorial/tree/ros2/launch) |
| `/cmd_vel` | `base_link` 기준 `TwistStamped` 속도 목표 | TurtleBot3 조종 출력, [ArduPilot `/ap/cmd_vel`](https://github.com/ArduPilot/ardupilot/blob/master/libraries/AP_DDS/README.md) |
| `/mavros/...` | MAVROS 토픽 네임스페이스 | [MAVROS 노드 문서](https://github.com/mavlink/mavros/blob/ros2/docs/nodes.md) |
| `map` → `base_link` | 고정 좌표계와 기체 좌표계 | [MAVROS 노드 문서](https://github.com/mavlink/mavros/blob/ros2/docs/nodes.md)의 기본 frame id |
| `use_mavros` | 하위 실행을 켜는 launch 인자 | ArduPilot [`use_dds_agent`](https://github.com/ArduPilot/ardupilot_gz/blob/main/ardupilot_gz_bringup/launch/robots/iris.launch.py) |

노드는 자기 토픽을 상대 이름으로, MAVROS 토픽을 `mavros/` 아래 상대 이름으로 쓴다.

## 패키지 추가 기준

실기 실행에 공유할 YAML 설정이 생기면 TurtleBot3 bringup처럼 `x650_bringup/param/`에 둔다. `x650_example`은 독립 실행 예제가 생겼을 때 패키지로 구성한다. Gazebo, MuJoCo처럼 물리 엔진별 모델과 브리지가 필요하면 `x650_sitl`에 넣지 않고 `x650_gazebo`, `x650_mujoco`처럼 엔진 이름으로 패키지를 만든다.

## 문서

| 문서 | 맡는 것 |
| --- | --- |
| README | 프로젝트 소개와 문서 진입점 |
| AGENTS | 작업 진입점과 파일별 책임 |
| [hardware](hardware.md) | 실기 연결: 네트워크, MAVROS 실행, 실기 파라미터 받기 |
| [simulation](simulation.md) | SITL과 Gazebo 설치·실행 절차 |
| [simulation_model](simulation_model.md) | 시뮬레이션 모델 수치와 근거, 검증 결과, 한계 |
| [operation](operation.md) | RViz2 표시, 속도 제어, 조이스틱 조종, 모델 미리보기 |
| [architecture](architecture.md) | 패키지 배치, 의존 방향, 노드 동작 기준 |
| [interfaces](interfaces.md) | 노드가 읽고 쓰는 토픽의 필드·단위와 MAVROS 발행 토픽 목록 |
| [conventions](conventions.md) | 이름, 패키지 추가, 문서 기준 |
| [troubleshooting](troubleshooting.md) | 증상별 원인, 확인 방법과 조치 |

실행 절차는 hardware, simulation, operation에 두고 다른 문서는 링크한다. 수치는 출처 종류(공식 자료, 실기 측정, 지정값, 추정)와 확인 날짜를 함께 적는다. 문제 해결은 확인한 환경·날짜와 함께 기록하며, 다른 문서는 증상을 만나는 위치에서 해당 항목으로 링크한다. [skills 문서 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/documents.md) · [skills 코드 문체](https://github.com/CheolMin-Yoon/skills/blob/main/docs/style.md)
