# 저장소 규칙

## 배치와 의존 방향

| 경로 | 담는 것 |
| --- | --- |
| [src/drone_monitor/](../src/drone_monitor/) | MAVROS 상태를 구독하는 노드, RViz2 설정, 모니터 launch |
| [docs/](.) | 연결 절차, 토픽 목록, 입력·출력 계약, 저장소 규칙 |
| `build/`, `install/`, `log/` | 로컬 colcon 산출물 |

ROS 2 패키지는 `src/` 아래에 두고 `package.xml`에 실행과 빌드에 필요한 의존성을 명시한다. colcon 산출물은 [.gitignore](../.gitignore)로 제외한다.

데이터는 Pixhawk의 MAVLink에서 MAVROS 토픽을 거쳐 모니터와 RViz2로 흐른다. 모니터의 공개 입력은 [텔레메트리 계약](telemetry.md)에 둔다.

## 패키지 구성 기준

ROS 2의 패키지 이름은 맡는 역할에 맞춰 정한다. 이 워크스페이스에서 기체 모델과 제어 코드가 생기면 다음 기준을 적용한다.

| 패키지 이름 예 | 맡는 일 | 추가 기준 |
| --- | --- | --- |
| `x650_description` | X650의 URDF/Xacro, 메시, 링크와 프레임 정의 | 검증할 모델 파일과 출처가 있을 때 |
| `drone_monitor` | 텔레메트리 구독 및 RViz2 표시 | 현재 사용 중 |
| `x650_control` | 프로젝트에서 직접 소유하는 제어 노드와 MAVROS 명령 인터페이스 | 제어 요구와 입력 계약이 정해졌을 때 |
| `x650_bringup` | 모델, 모니터, MAVROS 등 여러 패키지를 묶는 launch와 설정 | 조합을 반복해서 실행할 때 |

모델과 시각화에서 쓰는 프레임 이름은 기체 정의에서 가져온다. `robot_description`은 URDF를 전달할 때 쓰는 ROS 파라미터 이름이기도 하다. 그 역할의 패키지명은 기체 이름을 포함한 `x650_description`으로 둘 수 있다.

## 문서

README는 프로젝트 소개와 진입점, AGENTS는 파일별 책임, setup은 실행 절차를 맡는다. 토픽 목록에는 ROS 그래프에서 확인한 발행 토픽과 타입을 두고, 모니터가 쓰는 필드와 단위는 텔레메트리 계약에 둔다. 같은 사실을 여러 문서에 적기보다 해당 문서에 링크한다. [skills 저장소 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/rule.md) · [skills consumer 규칙](https://github.com/CheolMin-Yoon/skills/blob/main/docs/consumer.md)
