#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String
import math, json

class RadarNode(Node):
    def __init__(self):
        super().__init__('radar_node')
        self.declare_parameter('menzil', 60.0)
        self.declare_parameter('tarama_hizi', 9.0)
        self.radar_pos = [0.0, 0.0, 0.0]
        self.menzil = self.get_parameter('menzil').value
        self.tarama_hizi = self.get_parameter('tarama_hizi').value
        self.tarama_acisi = 0.0
        self.hedefler = {}
        self.roket_atamalari = {}

        self.alarm_pub = self.create_publisher(Bool, '/radar/alarm', 10)
        self.hedef_pub = self.create_publisher(String, '/radar/hedef_bilgi', 10)
        self.roket_komut_pub = self.create_publisher(String, '/roket/komut', 10)

        self.create_subscription(String, '/hedefler/konum', self.hedefler_callback, 10)
        self.create_subscription(String, '/roket/imha', self.roket_imha_callback, 10)
        self.create_timer(0.05, self.radar_tara)
        self.create_timer(1.0, self.durum_bildir)

        self.get_logger().info(f'🟢 Radar aktif! Menzil: {self.menzil}m')

    def hedefler_callback(self, msg):
        try:
            liste = json.loads(msg.data)
            self.hedefler = {h['id']: h for h in liste}
        except: pass

    def roket_imha_callback(self, msg):
        try:
            d = json.loads(msg.data)
            hid = d.get('hedef_id')
            if hid in self.roket_atamalari:
                del self.roket_atamalari[hid]
        except: pass

    def mesafe(self, h):
        return math.sqrt(sum((h[k]-self.radar_pos[i])**2 for i,k in enumerate(['x','y','z'])))

    def radar_tara(self):
        self.tarama_acisi = (self.tarama_acisi + self.tarama_hizi) % 360
        alarm = False
        tespit_listesi = []

        for hid, h in self.hedefler.items():
            m = self.mesafe(h)
            if m <= self.menzil:
                alarm = True
                tespit_listesi.append({**h, 'mesafe': round(m,2), 'tespit': True})
                # Her hedef için bir roket ata (henüz atanmadıysa)
                if hid not in self.roket_atamalari:
                    self.roket_atamalari[hid] = True
                    self.get_logger().warn(f'⚠️  Hedef #{hid} tespit! Mesafe: {m:.1f}m → Roket fırlatılıyor!')
                    komut = {'komut': 'FIRLAT', 'hedef_id': hid,
                             'hedef_x': h['x'], 'hedef_y': h['y'], 'hedef_z': h['z']}
                    km = String(); km.data = json.dumps(komut)
                    self.roket_komut_pub.publish(km)

        alarm_msg = Bool(); alarm_msg.data = alarm
        self.alarm_pub.publish(alarm_msg)

        if tespit_listesi:
            msg = String(); msg.data = json.dumps(tespit_listesi)
            self.hedef_pub.publish(msg)

    def durum_bildir(self):
        durum = "🔴 ALARM" if self.roket_atamalari else "🟢 Normal"
        self.get_logger().info(f'Radar: {durum} | Açı: {self.tarama_acisi:.0f}° | Hedef: {len(self.hedefler)} | Aktif roket: {len(self.roket_atamalari)}')

def main(args=None):
    rclpy.init(args=args)
    node = RadarNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
