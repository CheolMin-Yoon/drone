# 저장소 규칙

## 배치와 의존 방향

| 경로 | 담는 것 |
| --- | --- |
| [src/x650_description/](../src/x650_description/) | X650 URDF, 메시, 모델 미리보기용 RViz 설정 |
| [src/x650_bringup/](../src/x650_bringup/) | 실기, 모델 발행, RViz2 실행 설정 |
| [src/x650_interface/](../src/x650_interface/) | MAVROS 텔레메트리를 TF와 마커로 바꾸는 읽기 전용 상태 노드 |
| [src/x650_controller/](../src/x650_controller/) | 조이스틱 입력, 속도 목표 검증과 MAVROS 제어 노드 |
| [src/x650_sitl/](../src/x650_sitl/) | ArduPilot SITL과 실기 launch를 함께 실행하는 시뮬레이션 launch |
| [src/x650_gazebo/](../src/x650_gazebo/) | Gazebo 물리 모델, ArduPilot JSON SITL과 실기 launch 실행 |
| [docs/](.) | 연결 절차, 토픽 목록, 입력 계약, 문제 해결, 저장소 규칙 |
| `build/`, `install/`, `log/` | 로컬 colcon 산출물 |

ROS 2 패키지는 `src/` 아래에 두고 `package.xml`에 필요한 의존성을 명시한다. colcon 산출물은 [.gitignore](../.gitignore)로 제외한다.

`x650_bringup`은 `x650_description`의 모델과 MAVROS를 조합한다. 실기 launch는 MAVROS, 기체 모델 발행, `x650_interface`를 조합하며 `use_controller` 인자로 `x650_controller`를 실행한다. `use_joystick` 인자로 조이스틱 launch를 포함하며, 조이스틱이 다른 PC에 있으면 조이스틱 launch만 따로 실행한다. `rviz` 인자로 위치와 속도를 표시하는 RViz2 설정을 실행한다. 미리보기 launch는 기체 모델 발행과 RViz2를 조합한다. `x650_sitl`은 ArduPilot `ardupilot_sitl`의 SITL과 `x650_bringup`의 실기 launch를 조합한다. `x650_gazebo`는 Gazebo, `ardupilot_gazebo` 플러그인과 ArduPilot JSON SITL을 조합하고 `x650_bringup`을 재사용한다. 상태 및 제어 노드는 실행 시 bringup에서 YAML을 전달받는다.

## 이름 기준

패키지, launch, 실행 파일과 노드 이름은 ROBOTIS TurtleBot3 Humble을 따른다. 드론 토픽, 좌표계와 launch 인자는 MAVROS 문서와 ArduPilot ROS 2를 따른다. 대응하는 원본이 없는 이름은 기존 이름을 유지한다.

| 이 저장소 | 기준 | 원본 |
| --- | --- | --- |
| `x650_description`, `x650_bringup`, `x650_interface`, `x650_controller` | 기체 이름 접두어와 역할 접미어 | [TurtleBot3](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble), [REP-144](https://ros.org/reps/rep-0144.html) |
| `x650_sitl`, `sitl.launch.py` | ArduPilot SITL 실행 패키지와 launch | [ardupilot_sitl](https://github.com/ArduPilot/ardupilot/tree/master/Tools/ros2/ardupilot_sitl) |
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

README는 프로젝트 소개와 문서 진입점, AGENTS는 파일별 책임, setup은 실행 절차를 맡는다. 토픽 목록은 ROS 그래프에서 확인한 발행 토픽과 타입을, 텔레메트리 계약은 노드가 읽고 쓰는 토픽의 필드와 단위를 설명한다. 문제 해결은 증상별 원인, 확인 방법과 조치를 확인한 환경·날짜와 함께 기록하며, 다른 문서는 증상을 만나는 위치에서 해당 항목으로 링크한다. [skills 문서 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/documents.md) · [skills 코드 문체](https://github.com/CheolMin-Yoon/skills/blob/main/docs/style.md)
