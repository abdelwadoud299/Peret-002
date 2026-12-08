from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="p002_rover", executable="esp32_bridge_node", output="screen"),
        Node(package="p002_rover", executable="vision_yolo_node", output="screen"),
        Node(package="p002_rover", executable="patrol_nav_node", output="screen"),
        Node(package="p002_rover", executable="mission_fsm_node", output="screen"),
        Node(package="p002_rover", executable="mqtt_iot_bridge_node", output="screen"),
    ])
