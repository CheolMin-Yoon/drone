# 저장소 규칙

## 배치와 의존 방향

| 경로 | 담는 것 |
| --- | --- |
| [src/drone_description/](../src/drone_description/) | X650 URDF, 메시, 모델용 RViz 설정 |
| [src/drone_bringup/](../src/drone_bringup/) | 실기, 모델 발행, RViz2 미리보기와 듀얼센스 launch |
| [src/drone_control/](../src/drone_control/) | 듀얼센스 속도 목표, MAVROS 전송 조건, 실기 RViz2 표시 데이터 |
| [docs/](.) | 연결 절차, 토픽 목록, 입력 계약, 저장소 규칙 |
| `build/`, `install/`, `log/` | 로컬 colcon 산출물 |

ROS 2 패키지는 `src/` 아래에 두고 `package.xml`에 필요한 의존성을 명시한다. colcon 산출물은 [.gitignore](../.gitignore)로 제외한다.

`drone_bringup`은 `drone_description`의 모델을 사용한다. 실기 launch는 MAVROS와 기체 모델 발행을 조합한다. 미리보기 launch는 기체 모델 발행과 RViz2를 조합한다. 모델 자산과 실행 진입점의 배치는 ROBOTIS TurtleBot3 Humble을 참고했다. [TurtleBot3 Description](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble/turtlebot3_description) · [TurtleBot3 Bringup](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble/turtlebot3_bringup)

## 패키지 추가 기준

실기 실행에 공유할 YAML 설정이 생기면 `drone_bringup/config/`에 둔다. `drone_example`은 독립 실행 예제가 생겼을 때 패키지로 구성한다.

## 문서

README는 프로젝트 소개와 문서 진입점, AGENTS는 파일별 책임, setup은 실행 절차를 맡는다. 토픽 목록은 ROS 그래프에서 확인한 발행 토픽과 타입을, 텔레메트리 계약은 애플리케이션이 읽는 필드와 단위를 설명한다. [skills 저장소 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/rule.md)
