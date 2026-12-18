cmake_minimum_required(VERSION 3.8)
project(x650_bringup)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch param rviz DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/telemetry_rates.py DESTINATION lib/${PROJECT_NAME})

ament_package()
