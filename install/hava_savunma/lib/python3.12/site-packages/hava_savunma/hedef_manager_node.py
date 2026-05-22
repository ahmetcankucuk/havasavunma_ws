#!/usr/bin/env python3
"""
Hedef Manager - Çoklu hedef yönetimi + manuel hedef ekleme
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import math, json, threading

class Hedef:
    def __init__(self, hid, x, y, z, hiz_x=-15.0):
        self.id = hid
        self.konum = [x, y, z]
        self.hiz = [hiz_x, 2.0, 0.0]
        self.aktif = True
        self.imha = False

class HedefManagerNode(Node):
    def __init__(self):
        super().__init__('hedef_manager_node')
        self.hedefler = {}
        self.sonraki_id = 1

        self.konum_pub = self.create_publisher(String, '/hedefler/konum', 10)
        self.create_subscription(String, '/hedef/imha', self.imha_callback, 10)
        self.create_timer(0.05, self.guncelle)

        # Başlangıçta 2 otomatik hedef
        self.hedef_ekle(80.0, 0.0, 20.0)
        self.hedef_ekle(80.0, 30.0, 25.0)

        # Komut satırı thread
        self.cmd_thread = threading.Thread(target=self.komut_satiri, daemon=True)
        self.cmd_thread.start()

        self.get_logger().info('✈️  Hedef Manager başladı!')
        self.get_logger().info('   Komutlar: "ekle X Y Z" veya "liste" veya "temizle"')

    def hedef_ekle(self, x, y, z, hiz=-15.0):
        hid = self.sonraki_id
        self.hedefler[hid] = Hedef(hid, x, y, z, hiz)
        self.sonraki_id += 1
        self.get_logger().info(f'✈️  Hedef #{hid} eklendi: ({x}, {y}, {z})')
        return hid

    def imha_callback(self, msg):
        try:
            d = json.loads(msg.data)
            hid = d['hedef_id']
            if hid in self.hedefler:
                self.get_logger().warn(f'💥 Hedef #{hid} imha edildi! Yenisi geliyor...')
                del self.hedefler[hid]
                # Yeni hedef otomatik ekle
                self.hedef_ekle(80.0, 0.0, 20.0)
        except: pass

    def komut_satiri(self):
        import time
        time.sleep(2.0)
        print("\n" + "="*50)
        print("🎯 HEDEF KONTROL PANELI")
        print("="*50)
        print("Komutlar:")
        print("  ekle X Y Z  → Yeni hedef ekle (örn: ekle 80 20 15)")
        print("  liste       → Aktif hedefleri listele")
        print("  temizle     → Tüm hedefleri temizle")
        print("="*50)
        while True:
            try:
                cmd = input(">> ").strip().lower()
                if cmd.startswith("ekle"):
                    parts = cmd.split()
                    if len(parts) == 4:
                        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                        self.hedef_ekle(x, y, z)
                    else:
                        print("Kullanım: ekle X Y Z")
                elif cmd == "liste":
                    if not self.hedefler:
                        print("Aktif hedef yok.")
                    for hid, h in self.hedefler.items():
                        print(f"  Hedef #{hid}: ({h.konum[0]:.1f}, {h.konum[1]:.1f}, {h.konum[2]:.1f})")
                elif cmd == "temizle":
                    self.hedefler.clear()
                    print("Tüm hedefler temizlendi.")
                elif cmd:
                    print("Bilinmeyen komut.")
            except (EOFError, KeyboardInterrupt):
                break

    def guncelle(self):
        dt = 0.05
        t = self.get_clock().now().nanoseconds / 1e9
        hedef_listesi = []
        for hid, h in list(self.hedefler.items()):
            h.konum[0] += h.hiz[0] * dt
            h.konum[1] += (h.hiz[1] + math.sin(t * 0.5 + hid) * 3.0) * dt
            h.konum[2] = max(5.0, min(50.0, h.konum[2] + math.sin(t * 0.3 + hid) * 0.05))
            if h.konum[0] < -80.0:
                h.hiz[0] *= -1
            hedef_listesi.append({'id': hid, 'x': round(h.konum[0],2), 'y': round(h.konum[1],2), 'z': round(h.konum[2],2)})
        msg = String()
        msg.data = json.dumps(hedef_listesi)
        self.konum_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = HedefManagerNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
