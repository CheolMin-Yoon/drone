# 시뮬레이션 모델

[X650 Gazebo 모델](../src/x650_gazebo/models/x650/model.sdf)에 넣은 수치와 근거를 기록한다. 값마다 출처 종류를 구분한다.

- **공식 자료**: Holybro, T-Motor, ArduPilot이 공개한 사양과 시험값
- **실기 측정**: 이 기체의 Pixhawk에서 읽은 값
- **지정값**: 실측 전에 정해 둔 값
- **추정**: 다른 모델이나 근사식에서 옮긴 값

Holybro, PX4, ArduPilot 어디에도 X650 공식 시뮬레이션 모델은 없다. 그래서 형상은 이 저장소의 [X650 URDF](../src/x650_description/urdf/x650.urdf)에서, 로터·IMU·ArduPilot 플러그인 구성은 `ardupilot_gazebo`의 Iris 모델(LGPL-3.0)에서 가져왔다.

## 수치와 근거

| 항목 | 모델 값 | 근거 | 출처 종류 |
| --- | --- | --- | --- |
| 프레임 형상 | Holybro CAD 메시 | [x650_description](../src/x650_description/README.md) | 공식 자료 |
| 모터 위치 | `base_link`에서 (±0.22981, ±0.22981, 0.11) m, 대각 0.650 m | Holybro 휠베이스 650 mm | 공식 자료 |
| 모터 번호·회전 방향 | 1 앞 오른쪽, 2 뒤 왼쪽(반시계), 3 앞 왼쪽, 4 뒤 오른쪽(시계) | [ArduPilot Quad X](https://ardupilot.org/copter/docs/connect-escs-and-motors.html), 실기 `FRAME_CLASS 1`, `FRAME_TYPE 1` | 공식 자료, 실기 측정 |
| 전체 질량 | 3.0 kg (기체 2.85 + 로터 4×0.025 + IMU 0.05) | Holybro 키트 2.0 kg(배터리 제외)과 권장 6S 10000 mAh 배터리 1.2 kg | 지정값 |
| 관성 | ixx = iyy 0.0811, izz 0.1518 kg·m² | Sprayer URDF의 2 kg 관성을 질량비 1.425로 확대 | 추정 |
| 배터리 | 6S | 2026-12-18 Pixhawk `SYS_STATUS` 22.67 V, `BATT_CAPACITY` 10000 mAh | 실기 측정 |
| 추력 계수 | 4.77×10⁻⁵ N/(rad/s)² | T-Motor MN4014 KV330, 15×5 CF, 22.2 V: 100 %에서 1920 g, 6000 rpm | 공식 자료 |
| 최대 회전 속도 | 628 rad/s (6000 rpm) | 같은 시험의 100 % 회전수 | 공식 자료 |
| 반토크 | 100 %에서 0.42 N·m | 같은 시험의 264.18 W ÷ 628 rad/s | 공식 자료 |
| 프로펠러 | 15×5 시험값을 사용 | 키트는 Gemfan 1555(15×5.5)이며 지름이 같은 근사 | 추정 |
| 모터 출력 범위 | 1000–2000 µs → 회전 명령 0–1 | 실기 `MOT_PWM_MIN 1000`, `MOT_PWM_MAX 2000` | 실기 측정 |
| IMU 갱신, 물리 간격 | 1000 Hz, 1 ms | ArduCopter는 자이로 갱신이 `SCHED_LOOP_RATE`(400 Hz)의 1.8배 이상이어야 무장한다 | 공식 자료 |
| 착륙 지면 높이 | `base_link` 아래 0.278 m | URDF 착륙 스키드 충돌 형상 바닥 | 공식 자료(CAD) |

## 추력 모델

Gazebo `LiftDrag` 플러그인은 블레이드 압력 중심의 속도로 양력과 항력을 계산한다. 로터마다 블레이드 2개를 두고, 압력 중심은 15인치 프로펠러 반지름의 0.7배인 0.133 m에 둔다. 받음각은 `a0 = 0.3`, 양력 기울기는 `cla = 4.25`로 Iris와 같다. 정지 상태에서 로터 하나의 추력과 반토크는 아래와 같다.

```
T = ρ · ω² · r² · cla · a0 · A
Q = ρ · ω² · r³ · cda · a0 · A
ρ = 1.2041 kg/m³, r = 0.133 m
```

추력 계수 4.77×10⁻⁵에 맞춘 블레이드 면적은 `A = 0.001757 m²`이다. 반토크 0.42 N·m에 맞춘 항력 기울기는 `cda = 0.71`이다. 플러그인은 회전 명령에 비례해 회전 속도를 정하며, 명령 1.0은 628 rad/s다.

| 스로틀 | 회전수 | 실측 추력 | 모델 추력 |
| --- | --- | --- | --- |
| 50 % | 3900 rpm | 830 g | 811 g |
| 75 % | 5100 rpm | 1430 g | 1388 g |
| 100 % | 6000 rpm | 1920 g | 1920 g |

회전수 기준 추력은 시험값과 3 % 이내로 맞는다. 다만 실기 ESC는 스로틀 50 %에서 최대 회전수의 65 %를 내고, 모델은 명령에 회전수가 비례한다. 그래서 같은 추력에서 모델의 PWM 출력이 실기보다 높게 나온다. 3 kg 정지 비행에 필요한 로터당 추력은 750 g이다. 실기 시험표로는 50 %(830 g)보다 낮은 스로틀이고, 모델로는 393 rad/s(명령 0.625)다.

## 실기 파라미터

[x650_pixhawk.param](../src/x650_bringup/param/x650_pixhawk.param)은 2026-12-18 Pixhawk 6X(ArduCopter 4.7.3)에서 받은 1061개 파라미터다. [받는 방법](hardware.md#실기-파라미터-받기)

[Gazebo launch](../src/x650_gazebo/launch/gazebo.launch.py)는 실행할 때마다 이 파일에서 비행 거동 항목만 골라 SITL 기본값에 더한다. 2026-12-18 파일에서는 153개가 적용됐다.

| 구분 | 항목 | 이유 |
| --- | --- | --- |
| 적용 | `ATC_`, `PSC_`, `MOT_`, `ANGLE_MAX`, `PILOT_`, `WPNAV_`, `LOIT_`, `GUID_`, `LAND_`, `RTL_`, `TKOFF_`, `DISARM_DELAY`, `FRAME_`, `INS_GYRO_FILTER`, `INS_ACCEL_FILTER` | 자세·위치 제어, 모터 출력 곡선, 비행 모드 거동 |
| 제외 | `MOT_PWM_TYPE`(실기 6, DShot600), `MOT_PWM_MIN`, `MOT_PWM_MAX` | SITL과 Gazebo 플러그인의 PWM 출력 방식과 다르다 |
| 제외 | `FS_*` | 실기 페일세이프(`FS_GCS_ENABLE 5` 등)가 시뮬레이션의 지상국 구성에서 의도치 않게 발동할 수 있다 |
| 제외 | `NET_`, `SERIAL`, `BRD_`, `COMPASS_`, `INS_*OFFS`, `BATT_`, `GPS_` 등 | 통신, 보드, 센서 보정과 배터리 감지 하드웨어 설정 |

2026-12-18 기준 실기 값은 대부분 ArduCopter 기본값이다. 예를 들어 `ATC_RAT_RLL_P 0.135`, `MOT_THST_HOVER 0.35`, `MOT_HOVER_LEARN 2`이고, 배터리 전압 보상 `MOT_BAT_VOLT_MAX/MIN`은 0이다.

## 검증

2026-12-18 Jetson Orin, Gazebo Sim 8.16.0, ArduCopter 4.7.3 JSON SITL에서 확인했다.

| 확인 | 결과 |
| --- | --- |
| 착륙 상태 30초 | odom 위치 (0.00, 0.00, 0.00) m 유지, roll·pitch 0° |
| GUIDED 이륙 3 m | 2.93 m 도달 |
| 정지 비행 20초 | 3.00 m 유지, 수평 위치 변화 없음, roll·pitch ±0.04° 이내 |
| 정지 비행 모터 출력 | 4개 모두 1639 µs(명령 0.639). 이론값 명령 0.625와 비슷하다 |
| `/cmd_vel` yaw 0.5 rad/s | 실제 0.47 rad/s, 고도 3.00 m 유지 |
| 실행 속도 | 실제 시간의 약 0.9~1.0배 |

## 한계와 다음 측정

| 항목 | 지금 상태 | 개선 방법 |
| --- | --- | --- |
| 전체 질량 | 지정값 3 kg | 배터리와 탑재 장비를 단 비행 상태로 저울 측정 |
| 관성 | 질량비로 확대한 추정 | 장비 배치를 반영해 다시 계산하거나 진자 시험 |
| 정지 비행 스로틀 | 기본값 0.35 | 실기 정지 비행으로 `MOT_THST_HOVER`를 학습한 뒤 파라미터를 다시 받는다 |
| ESC 스로틀 곡선 | 명령에 회전수가 비례 | 시험표의 스로틀–회전수 관계를 반영하는 출력 곡선 |
| 프로펠러 | 15×5 시험값 | Gemfan 1555 시험값 |
| 기체 항력, 바람 | 모델에 없음 | 필요할 때 기체 항력과 바람 플러그인 추가 |
| 배터리 전압 강하 | 모델에 없음 | 필요할 때 SITL 배터리 시뮬레이션 사용 |

## 출처

- [Holybro X650 개요: 키트 무게, 배터리, 모터·프로펠러 구성](https://docs.holybro.com/drone-development-kit/x650-development-kit/overview)
- [Holybro X650 모터 사양: T-Motor MN4014 KV330 시험 보고서 MN.00026](https://docs.holybro.com/drone-development-kit/x650-development-kit/motor-specifications)
- [ArduPilot Gazebo 연동](https://ardupilot.org/dev/docs/sitl-with-gazebo.html), [ardupilot_gazebo](https://github.com/ArduPilot/ardupilot_gazebo)
- [Gazebo LiftDrag 시스템](https://gazebosim.org/api/sim/8/classgz_1_1sim_1_1systems_1_1LiftDrag.html)
