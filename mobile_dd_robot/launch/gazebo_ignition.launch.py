import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    # ================== Robot & Package ==================
    robot_name = 'new_robot'
    package_name = 'mobile_dd_robot'

    # ================== Load URDF/Xacro ==================
    model_file = os.path.join(
        get_package_share_directory(package_name),
        'model',
        'line_ign.urdf.xacro'
    )
    robot_description_config = xacro.process_file(model_file)
    robot_description = robot_description_config.toxml()

    # ================== Ignition World ==================
    world_file = os.path.join(
        get_package_share_directory(package_name),
        'worlds',
        'empty.sdf'
    )

    ign_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_ign_gazebo'),
                'launch',
                'ign_gazebo.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': f'-r {world_file}'
        }.items()
    )

    # ================== Robot State Publisher ==================
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }]
    )

    # ================== Spawn Entity in Gazebo ==================
    spawn_entity_node = Node(
        package='ros_ign_gazebo',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', robot_name,
            '-z', '0.05'
        ],
        output='screen'
    )

    # ================== ROS–Gazebo Bridge ==================
    bridge_params = os.path.join(
        get_package_share_directory(package_name),
        'parameters',
        'bridge_parameters.yaml'
    )

    ros_gz_bridge_node = TimerAction(
        period=5.0,  # delay in seconds to ensure Gazebo is ready
        actions=[
            Node(
                package='ros_gz_bridge',
                executable='parameter_bridge',
                name='ros_gz_bridge',
                output='screen',
                arguments=[
                    '--ros-args',
                    '-p', f'config_file:={bridge_params}'
                ]
            )
        ]
    )
    # ================== RViz2 Node ==================
    rviz_config_file = os.path.join(
        get_package_share_directory(package_name),
        'rviz',
        'new.rviz'  # make sure this file exists
    )
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file]
    )


    # ================== Launch Description ==================
    ld = LaunchDescription()
    ld.add_action(ign_launch)
    ld.add_action(robot_state_publisher_node)
    ld.add_action(spawn_entity_node)
    ld.add_action(ros_gz_bridge_node)
    ld.add_action(rviz_node) 
    return ld
