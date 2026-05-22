#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import math, json

class HedefNode(Node):
    def __init__(self):
        super().__init__('hedef_node')
        self.konum = [80.0, 0.0, 20.0]
        self.hiz = [-15.0, 2.0, 0.0]
        self.imha_sayisi = 0
        self.konum_pub = self.create_publisher(String, '/hedef/konum', 10)
        self.create_timer(0.05, self.guncelle)
        self.get_logger().info('✈️  Hedef uçak başladı!')

    def yeniden_dogan(self):
        """İmha sonrası yeni hedef"""
        self.imha_sayisi += 1
        self.konum = [80.0, 0.0, 20.0]
        self.hiz = [-15.0, 2.0, 0.0]
        self.get_logger().warn(f'✈️  YENİ HEDEF #{self.imha_sayisi} fırlatıldı!')

    def guncelle(self):
        dt = 0.05
        t = self.get_clock().now().nanoseconds / 1e9
        self.konum[0] += self.hiz[0] * dt
        self.konum[1] += (self.hiz[1] + math.sin(t * 0.5) * 3.0) * dt
        self.konum[2] = max(5.0, min(50.0, self.konum[2] + math.sin(t * 0.3) * 0.05))
        if self.konum[0] < -80.0:
            self.yeniden_dogan()
        msg = String()
        msg.data = json.dumps({'x': round(self.konum[0],2), 'y': round(self.konum[1],2), 'z': round(self.konum[2],2)})
        self.konum_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = HedefNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
