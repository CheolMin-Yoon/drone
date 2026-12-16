cmake_minimum_required(VERSION 3.8)
project(drone_control)

find_package(ament_cmake REQUIRED)

install(PROGRAMS scripts/joy_velocity scripts/flight_view DESTINATION lib/${PROJECT_NAME})

ament_package()
