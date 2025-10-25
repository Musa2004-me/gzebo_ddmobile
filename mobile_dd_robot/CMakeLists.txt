cmake_minimum_required(VERSION 3.8)
project(mobile_dd_robot)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Dependencies
find_package(ament_cmake REQUIRED)
find_package(robot_state_publisher REQUIRED)
find_package(xacro REQUIRED)
find_package(gazebo_ros REQUIRED)
find_package(ros_gz_sim REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(ros2_control REQUIRED)
find_package(controller_manager REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(gazebo_ros2_control REQUIRED)
find_package(joint_state_broadcaster REQUIRED)
find_package(diff_drive_controller REQUIRED)
find_package(sensor_msgs REQUIRED)
# Only needed if you write C++ nodes:
# find_package(rclcpp REQUIRED)

# Install launch/config/worlds files
install(DIRECTORY
  launch
  config
  worlds
  DESTINATION share/${PROJECT_NAME}
)
# Install Python nodes
install(PROGRAMS
  scripts/control_keys.py
  ${CMAKE_CURRENT_SOURCE_DIR}/scripts/wheel_key_control.py
  DESTINATION lib/${PROJECT_NAME}
)
# Install models (URDF/Xacro and meshes)
install(DIRECTORY
  model
  meshes
  collision
  DESTINATION share/${PROJECT_NAME}
)

# RViz config
install(DIRECTORY
  rviz
  DESTINATION share/${PROJECT_NAME}/
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
