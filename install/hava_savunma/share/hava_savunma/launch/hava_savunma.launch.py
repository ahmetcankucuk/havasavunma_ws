from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='hava_savunma', executable='hedef_node', name='hedef_node', output='screen'),
        Node(package='hava_savunma', executable='radar_node', name='radar_node', output='screen'),
        Node(package='hava_savunma', executable='roket_node', name='roket_node', output='screen'),
    ])
