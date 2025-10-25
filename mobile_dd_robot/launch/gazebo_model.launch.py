import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # Robot and package names
    robot_name = 'differential_drive_robot'
    package_name = 'mobile_dd_robot'

    # Paths to xacro and world files
    model_file = os.path.join(get_package_share_directory(package_name), 'model', 'robot.xacro')
    world_file = os.path.join(get_package_share_directory(package_name), 'worlds', 'new.world')

    # Process Xacro file to get robot description
    robot_description_config = xacro.process_file(model_file)
    robot_description = robot_description_config.toxml()  # Humble-compatible

    # Launch Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world_file}.items()
    )

    # Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description,
                     'use_sim_time': True}]
    )

    # Spawn robot in Gazebo
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', robot_name],
        output='screen'
    )

    # Create LaunchDescription and add actions
    ld = LaunchDescription()
    ld.add_action(gazebo_launch)
    ld.add_action(robot_state_publisher_node)
    ld.add_action(spawn_entity_node)

    return ld
