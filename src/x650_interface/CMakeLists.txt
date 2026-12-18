cmake_minimum_required(VERSION 3.8)
project(x650_interface)

find_package(ament_cmake REQUIRED)

install(PROGRAMS scripts/state_interface_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
