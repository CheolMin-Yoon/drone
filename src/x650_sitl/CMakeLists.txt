cmake_minimum_required(VERSION 3.8)
project(x650_sitl)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

ament_package()
