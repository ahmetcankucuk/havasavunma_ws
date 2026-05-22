#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from visualization_msgs.msg import Marker
import math, json

class RoketNode(Node):
    def __init__(self):
        super().__init__('roket_node')
        self.aktif = False
        self.konum = [0.0, 0.0, 5.0]
        self.hiz = [0.0, 0.0, 0.0]
        self.hedef_konum = None
        self.max_hiz = 80.0
        self.ivme = 30.0
        self.ucus_suresi = 0.0
        self.bekleme_suresi = 0.0
        self.konum_pub = self.create_publisher(String, '/roket/konum', 10)
        self.create_subscription(String, '/roket/komut', self.komut_callback, 10)
        self.create_subscription(String, '/radar/hedef_bilgi', self.hedef_guncelle, 10)
        self.create_timer(0.02, self.fizik_guncelle)
        self.get_logger().info('🚀 Roket hazır!')

    def komut_callback(self, msg):
        try:
            d = json.loads(msg.data)
            if d['komut'] == 'FIRLAT' and not self.aktif:
                self.aktif = True
                self.hedef_konum = [d['hedef_x'], d['hedef_y'], d['hedef_z']]
                self.konum = [0.0, 0.0, 5.0]
                self.hiz = [0.0, 0.0, 20.0]
                self.ucus_suresi = 0.0
                self.get_logger().warn(f'🚀 FIRLADI! Hedef: {self.hedef_konum}')
        except: pass

    def hedef_guncelle(self, msg):
        try:
            d = json.loads(msg.data)
            if d['tespit'] and self.aktif:
                self.hedef_konum = [d['x'], d['y'], d['z']]
        except: pass

    def fizik_guncelle(self):
        dt = 0.02

        # Aktif değilse üste yayınla (kaybolmasın)
        if not self.aktif:
            msg = String()
            msg.data = json.dumps({'x': 0.0, 'y': 0.0, 'z': -10.0, 'mesafe': 0.0, 'aktif': False})
            self.konum_pub.publish(msg)
            return

        if self.hedef_konum is None: return
        self.ucus_suresi += dt

        dx = [self.hedef_konum[i] - self.konum[i] for i in range(3)]
        dist = math.sqrt(sum(x**2 for x in dx))

        if dist <= 5.0:
            self.get_logger().warn(f'💥 HEDEF İMHA! Süre: {self.ucus_suresi:.1f}s')
            self.aktif = False
            self.konum = [0.0, 0.0, -10.0]  # Görünmez yere taşı
            return

        mag = dist
        yon = [x/mag for x in dx]
        hiz_mag = math.sqrt(sum(v**2 for v in self.hiz))
        hiz_yon = [v/hiz_mag for v in self.hiz] if hiz_mag > 0.1 else yon
        for i in range(3):
            self.hiz[i] += 4.0 * (yon[i] - hiz_yon[i]) * self.ivme * dt
        hiz_mag = math.sqrt(sum(v**2 for v in self.hiz))
        if hiz_mag > self.max_hiz:
            self.hiz = [v * self.max_hiz / hiz_mag for v in self.hiz]
        for i in range(3):
            self.konum[i] += self.hiz[i] * dt

        msg = String()
        msg.data = json.dumps({'x': round(self.konum[0],2), 'y': round(self.konum[1],2), 'z': round(self.konum[2],2), 'mesafe': round(dist,1), 'aktif': True})
        self.konum_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = RoketNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
