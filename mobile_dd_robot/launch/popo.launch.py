import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, ExecuteProcess
from launch.event_handlers import OnShutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    robot_name = "new_robot"
    package_name = "mobile_dd_robot"

    world_file = os.path.join(
        get_package_share_directory(package_name), "worlds", "new.world"
    )

    # Robot State Publisher
    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory(package_name), "launch", "popo_2.launch.py"
            )
        ]),
        launch_arguments={"use_sim_time": "true"}.items(),
    )

    # Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory("gazebo_ros"), "launch", "gazebo.launch.py"
            )
        ]),
        launch_arguments={"world": world_file, "gui": "true"}.items(),
    )

    # ros2_control_node (loads controllers from yaml)
    control_yaml = os.path.join(
        get_package_share_directory(package_name), "config", "control_wheels.yaml"
    )

    ros2_control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[control_yaml],
        output="screen",
    )

    # Spawn robot
    spawn_entity = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=["-topic", "robot_description", "-entity", robot_name],
        output="screen",
    )

    # Spawners (must come AFTER ros2_control_node)
    diff_drive_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_cont"],
    )

    joint_broad_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_broad"],
    )

    # You don’t need left/right wheel controllers if you use diff_cont
    # Remove left_wheel_spawner and right_wheel_spawner

    # Cleanup: kill gzserver & gzclient on shutdown
    cleanup = RegisterEventHandler(
        OnShutdown(
            on_shutdown=[
                ExecuteProcess(cmd=["pkill", "-9", "gzserver"], shell=False),
                ExecuteProcess(cmd=["pkill", "-9", "gzclient"], shell=False),
            ]
        )
    )

    return LaunchDescription(
        [
            rsp,
            gazebo,
            ros2_control_node,
            spawn_entity,
            diff_drive_spawner,
            joint_broad_spawner,
            cleanup,
        ]
    )
