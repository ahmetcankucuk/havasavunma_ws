import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class AirDefenseSystem(Node):
    def __init__(self):
        super().__init__('defense_system')
        # Hedefin (uçak) konumunu dinle
        self.subscription = self.create_subscription(Pose, '/turtle1/pose', self.track_target, 10)
        # Füzenin (interceptor) hızını kontrol et
        self.publisher = self.create_publisher(Twist, '/missile/cmd_vel', 10)
        self.missile_pose = Pose()

    def track_target(self, target_pose):
        # Basit takip algoritması (P-Controller)
        msg = Twist()
        
        # Aradaki mesafe ve açıyı hesapla
        diff_x = target_pose.x - self.missile_pose.x
        diff_y = target_pose.y - self.missile_pose.y
        distance = math.sqrt(diff_x**2 + diff_y**2)
        
        # Eğer hedef yakınsa füze hızlansın
        if distance > 0.5:
            msg.linear.x = 2.0  # İleri hız
            # Hedefe doğru dönme açısı
            angle_to_target = math.atan2(diff_y, diff_x)
            msg.angular.z = 4.0 * (angle_to_target - self.missile_pose.theta)
        
        self.publisher.publish(msg)

# ... (ROS ana döngü kodları)