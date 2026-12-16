# drone_description

`urdf/x650.urdf`는 X650 프레임 외형을 보여 주는 RViz2용 모델이다. Holybro가 제공하는 모델의 형식은 STEP이며 이 패키지의 URDF는 ROS 2용으로 작성했다. [Holybro X650 다운로드](https://docs.holybro.com/drone-development-kit/x650-development-kit/download)

`meshes/x650_frame.stl`은 원본 프로젝트에서 Holybro의 X650 STEP을 FreeCAD로 변환한 프레임 메시다. Holybro에서 받은 STEP과 변환에 사용한 STEP은 줄바꿈을 제외한 내용이 동일하다. RViz2에는 면 수를 줄인 `x650_frame_preview.stl`을 사용한다. 모델에는 프레임과 랜딩기어의 시각 형상이 들어 있다. 원본 프로젝트의 MIT 고지는 [LICENSE](LICENSE)에 보존했다. [프레임 변환 코드](https://github.com/Dr1zak/261-MSC-SPRAY-COAT-DRONE/blob/8ab19fb3d8d018a8970db07555971158eb3da579/scripts/export_x650_frame.py)
