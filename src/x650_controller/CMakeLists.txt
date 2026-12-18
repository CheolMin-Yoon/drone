cmake_minimum_required(VERSION 3.8)
project(x650_controller)

find_package(ament_cmake REQUIRED)

install(PROGRAMS
  scripts/velocity_controller_node.py
  scripts/joystick_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
