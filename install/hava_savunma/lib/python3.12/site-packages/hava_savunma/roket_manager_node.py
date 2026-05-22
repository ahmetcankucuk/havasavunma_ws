#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import math, json

class Roket:
    def __init__(self, rid):
        self.id = rid
        self.aktif = False
        self.konum = [0.0, 0.0, -10.0]
        self.hiz = [0.0, 0.0, 0.0]
        self.hedef_id = None
        self.hedef_konum = None
        self.ucus_suresi = 0.0

class RoketManagerNode(Node):
    def __init__(self):
        super().__init__('roket_manager_node')
        self.max_roket = 3
        self.roketler = {i: Roket(i) for i in range(1, self.max_roket+1)}
        self.hedefler = {}

        self.konum_pub = self.create_publisher(String, '/roketler/konum', 10)
        self.imha_pub = self.create_publisher(String, '/roket/imha', 10)

        self.create_subscription(String, '/roket/komut', self.komut_callback, 10)
        self.create_subscription(String, '/radar/hedef_bilgi', self.hedef_guncelle, 10)
        self.create_subscription(String, '/hedefler/konum', self.hedefler_callback, 10)
        self.create_timer(0.02, self.fizik_guncelle)

        self.get_logger().info(f'🚀 {self.max_roket} roket hazır!')

    def hedefler_callback(self, msg):
        try:
            liste = json.loads(msg.data)
            self.hedefler = {h['id']: h for h in liste}
        except: pass

    def hedef_guncelle(self, msg):
        try:
            liste = json.loads(msg.data)
            for h in liste:
                for r in self.roketler.values():
                    if r.aktif and r.hedef_id == h['id']:
                        r.hedef_konum = [h['x'], h['y'], h['z']]
        except: pass

    def bos_roket(self):
        for r in self.roketler.values():
            if not r.aktif:
                return r
        return None

    def komut_callback(self, msg):
        try:
            d = json.loads(msg.data)
            if d['komut'] == 'FIRLAT':
                r = self.bos_roket()
                if r:
                    r.aktif = True
                    r.hedef_id = d['hedef_id']
                    r.hedef_konum = [d['hedef_x'], d['hedef_y'], d['hedef_z']]
                    r.konum = [0.0, 0.0, 5.0]
                    r.hiz = [0.0, 0.0, 40.0]
                    r.ucus_suresi = 0.0
                    self.get_logger().warn(f'🚀 Roket #{r.id} fırlatıldı → Hedef #{r.hedef_id}')
                else:
                    self.get_logger().warn('⚠️  Tüm roketler meşgul!')
        except: pass

    def fizik_guncelle(self):
        dt = 0.02
        roket_listesi = []

        for r in self.roketler.values():
            if not r.aktif:
                roket_listesi.append({'id': r.id, 'x': 0.0, 'y': 0.0, 'z': -10.0, 'aktif': False})
                continue

            # Hedef konumunu güncelle
            if r.hedef_id in self.hedefler:
                h = self.hedefler[r.hedef_id]
                r.hedef_konum = [h['x'], h['y'], h['z']]

            if r.hedef_konum is None: continue
            r.ucus_suresi += dt

            dx = [r.hedef_konum[i] - r.konum[i] for i in range(3)]
            dist = math.sqrt(sum(x**2 for x in dx))

            if dist <= 5.0:
                self.get_logger().warn(f'💥 Roket #{r.id} → Hedef #{r.hedef_id} İMHA! Süre: {r.ucus_suresi:.1f}s')
                imha_msg = String()
                imha_msg.data = json.dumps({'roket_id': r.id, 'hedef_id': r.hedef_id})
                self.imha_pub.publish(imha_msg)
                r.aktif = False
                r.konum = [0.0, 0.0, -10.0]
                r.hedef_id = None
                r.hedef_konum = None
                roket_listesi.append({'id': r.id, 'x': 0.0, 'y': 0.0, 'z': -10.0, 'aktif': False})
                continue

            # PN güdüm
            yon = [x/dist for x in dx]
            hiz_mag = math.sqrt(sum(v**2 for v in r.hiz))
            hiz_yon = [v/hiz_mag for v in r.hiz] if hiz_mag > 0.1 else yon
            for i in range(3):
                r.hiz[i] += 4.0 * (yon[i] - hiz_yon[i]) * 30.0 * dt
            hiz_mag = math.sqrt(sum(v**2 for v in r.hiz))
            if hiz_mag > 150.0:
                r.hiz = [v * 150.0 / hiz_mag for v in r.hiz]
            for i in range(3):
                r.konum[i] += r.hiz[i] * dt

            roket_listesi.append({'id': r.id, 'x': round(r.konum[0],2), 'y': round(r.konum[1],2), 'z': round(r.konum[2],2), 'aktif': True, 'mesafe': round(dist,1)})

        msg = String()
        msg.data = json.dumps(roket_listesi)
        self.konum_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = RoketManagerNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
