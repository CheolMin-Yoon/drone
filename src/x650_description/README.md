# x650_description

`urdf/x650.urdf`는 X650 프레임 외형을 보여 주는 RViz2용 모델이다. Holybro가 제공하는 모델의 형식은 STEP이며 이 패키지의 URDF는 ROS 2용으로 작성했다. [Holybro X650 다운로드](https://docs.holybro.com/drone-development-kit/x650-development-kit/download)

`meshes/x650_frame.stl`은 원본 프로젝트에서 Holybro의 X650 STEP을 FreeCAD로 변환한 프레임 메시다. Holybro에서 받은 STEP과 변환에 사용한 STEP은 줄바꿈을 제외한 내용이 동일하다. RViz2에는 면 수를 줄인 `x650_frame_preview.stl`을 사용한다. 모델에는 프레임과 랜딩기어의 시각 형상이 들어 있다. 원본 프로젝트의 MIT 고지는 [LICENSE](LICENSE)에 보존했다. [프레임 변환 코드](https://github.com/Dr1zak/261-MSC-SPRAY-COAT-DRONE/blob/8ab19fb3d8d018a8970db07555971158eb3da579/scripts/export_x650_frame.py)

`base_link`의 질량·관성, 충돌 형상(몸체, 팔, 모터, 탑재 레일, 랜딩기어)과 프로펠러 회전면 크기는 [원본 Sprayer URDF](https://github.com/Dr1zak/261-MSC-SPRAY-COAT-DRONE/blob/fffa7272c82f5496b9d26bd703c1cda29e9ca15c/x650_mount/urdf/x650_sprayer.urdf)의 기체 부분에서 가져왔다. 질량 2 kg은 원본의 추정값이며 배터리와 탑재 장비를 포함한 실측값이 아니다. 질량·관성은 KDL이 루트 링크의 관성을 지원하지 않으므로 `base_link`에 고정한 `base_inertia`에 둔다. `motor_1`~`motor_4`는 `base_link`에서 (±0.22981, ±0.22981, 0.11) m에 있는 프로펠러 회전면 중심 프레임이며, ArduPilot Quad X 번호(1 앞 오른쪽, 2 뒤 왼쪽, 3 앞 왼쪽, 4 뒤 오른쪽)를 따른다. 번호는 `/mavros/rc/out`의 채널 1~4와 같다. 프로펠러 회전면 원판은 각 `motor_N` 링크의 시각 형상이며, `base_link`에 함께 두면 RViz2가 원판 재질 색을 적용하지 않는다. [ArduPilot 모터 순서](https://ardupilot.org/copter/docs/connect-escs-and-motors.html)
