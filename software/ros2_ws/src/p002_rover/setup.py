from setuptools import find_packages, setup

package_name = "p002_rover"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/p002_bringup.launch.py"]),
    ],
    install_requires=["setuptools", "pyserial", "paho-mqtt", "numpy"],
    zip_safe=True,
    maintainer="Abdelwadoud",
    maintainer_email="abdelwadoud299@gmail.com",
    description="PERET-002 ROS 2 Humble control, perception, and MQTT IoT stack",
    license="MIT",
    entry_points={
        "console_scripts": [
            "esp32_bridge_node = p002_rover.esp32_bridge_node:main",
            "vision_yolo_node = p002_rover.vision_yolo_node:main",
            "patrol_nav_node = p002_rover.nodes:main_patrol",
            "mission_fsm_node = p002_rover.nodes:main_fsm",
            "mqtt_iot_bridge_node = p002_rover.mqtt_iot_bridge_node:main",
        ],
    },
)
