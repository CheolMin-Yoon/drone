# X650 Pixhawk 6X ROS 2 워크스페이스

Jetson의 ROS 2 Humble에서 MAVROS로 Pixhawk 6X의 ArduPilot 텔레메트리를 읽고, RViz2에서 Holybro X650 프레임 모델을 확인한다. `x650_description`은 기체 모델을, `x650_bringup`은 실행 진입점을, `x650_interface`는 MAVROS 상태를 RViz2용 TF와 마커로 바꾸는 노드를 담는다. `x650_controller`는 MAVROS를 통한 속도 목표 제어 패키지다. `x650_sitl`은 실기 대신 ArduPilot SITL에 같은 launch를 연결하고 `x650_gazebo`는 Gazebo 물리 모델과 ArduPilot JSON SITL을 연결한다. 패키지 구성은 ROBOTIS TurtleBot3를 따른다.

| 문서 | 담는 것 |
| --- | --- |
| [실기 연결](docs/hardware.md) | 유선 연결, colcon 빌드, MAVROS 실행, 실기 파라미터 받기 |
| [시뮬레이션](docs/simulation.md) | ArduPilot SITL과 Gazebo 설치·실행 |
| [시뮬레이션 모델](docs/simulation_model.md) | Gazebo X650 모델의 질량·추력 수치와 근거, 검증 결과 |
| [운용](docs/operation.md) | RViz2 표시, 속도 제어, 조이스틱 조종, 모델 미리보기 |
| [구조](docs/architecture.md) | 패키지 배치, 의존 방향, 노드 설계 |
| [인터페이스](docs/interfaces.md) | 노드 입출력 토픽과 단위, MAVROS 발행 토픽 목록 |
| [규칙](docs/conventions.md) | 이름, 패키지 추가, 문서 기준 |
| [문제 해결](docs/troubleshooting.md) | 증상별 원인, 확인 방법과 조치 |
| [AGENTS](AGENTS.md) | 작업 진입점과 파일별 책임 |
