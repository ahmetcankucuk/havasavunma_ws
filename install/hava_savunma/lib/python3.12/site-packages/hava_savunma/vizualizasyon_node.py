#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray
from std_msgs.msg import String, Bool
from geometry_msgs.msg import Point
import json, math

class VizNode(Node):
    def __init__(self):
        super().__init__('vizualizasyon_node')
        self.hedefler = {}
        self.roketler = {}
        self.alarm = False
        self.marker_pub = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)
        self.create_subscription(String, '/hedefler/konum', self.hedef_cb, 10)
        self.create_subscription(String, '/roketler/konum', self.roket_cb, 10)
        self.create_subscription(Bool, '/radar/alarm', self.alarm_cb, 10)
        self.create_timer(0.1, self.yayinla)
        self.get_logger().info('👁️  Görselleştirme başladı!')

    def hedef_cb(self, msg):
        try:
            liste = json.loads(msg.data)
            self.hedefler = {h['id']: h for h in liste}
        except: pass

    def roket_cb(self, msg):
        try:
            liste = json.loads(msg.data)
            self.roketler = {r['id']: r for r in liste}
        except: pass

    def alarm_cb(self, msg):
        self.alarm = msg.data

    def yayinla(self):
        markers = MarkerArray()
        t = self.get_clock().now().to_msg()
        mid = 0

        # Radar kulesi
        m = Marker()
        m.header.frame_id = 'map'; m.header.stamp = t
        m.ns = 'radar'; m.id = mid; mid += 1
        m.type = Marker.CYLINDER; m.action = Marker.ADD
        m.pose.position.z = 2.0; m.pose.orientation.w = 1.0
        m.scale.x = 1.0; m.scale.y = 1.0; m.scale.z = 4.0
        m.color.r = 0.5; m.color.g = 0.5; m.color.b = 0.5; m.color.a = 1.0
        markers.markers.append(m)

        # Radar menzil dairesi
        m2 = Marker()
        m2.header.frame_id = 'map'; m2.header.stamp = t
        m2.ns = 'menzil'; m2.id = mid; mid += 1
        m2.type = Marker.LINE_STRIP; m2.action = Marker.ADD
        m2.scale.x = 0.5; m2.pose.orientation.w = 1.0
        m2.color.r = 1.0 if self.alarm else 0.0
        m2.color.g = 0.0 if self.alarm else 1.0
        m2.color.a = 0.8
        for i in range(37):
            a = math.radians(i * 10)
            p = Point(); p.x = 60.0*math.cos(a); p.y = 60.0*math.sin(a); p.z = 0.1
            m2.points.append(p)
        markers.markers.append(m2)

        # Hedefler
        for hid, h in self.hedefler.items():
            # Uçak gövdesi
            m3 = Marker()
            m3.header.frame_id = 'map'; m3.header.stamp = t
            m3.ns = 'hedef'; m3.id = mid; mid += 1
            m3.type = Marker.CUBE; m3.action = Marker.ADD
            m3.pose.position.x = float(h['x'])
            m3.pose.position.y = float(h['y'])
            m3.pose.position.z = float(h['z'])
            m3.pose.orientation.w = 1.0
            m3.scale.x = 6.0; m3.scale.y = 3.0; m3.scale.z = 1.5
            m3.color.r = 0.1; m3.color.g = 0.1; m3.color.b = 0.9; m3.color.a = 1.0
            markers.markers.append(m3)
            # Etiket
            ml = Marker()
            ml.header.frame_id = 'map'; ml.header.stamp = t
            ml.ns = 'hedef_label'; ml.id = mid; mid += 1
            ml.type = Marker.TEXT_VIEW_FACING; ml.action = Marker.ADD
            ml.pose.position.x = float(h['x']); ml.pose.position.y = float(h['y'])
            ml.pose.position.z = float(h['z']) + 6.0; ml.pose.orientation.w = 1.0
            ml.scale.z = 3.0
            ml.color.r = 1.0; ml.color.g = 1.0; ml.color.b = 0.0; ml.color.a = 1.0
            ml.text = f'✈ HEDEF #{hid}'
            markers.markers.append(ml)

        # Roketler
        for rid, r in self.roketler.items():
            if not r.get('aktif', False): continue
            m4 = Marker()
            m4.header.frame_id = 'map'; m4.header.stamp = t
            m4.ns = 'roket'; m4.id = mid; mid += 1
            m4.type = Marker.ARROW; m4.action = Marker.ADD
            m4.pose.position.x = float(r['x'])
            m4.pose.position.y = float(r['y'])
            m4.pose.position.z = float(r['z'])
            m4.pose.orientation.w = 1.0
            m4.scale.x = 4.0; m4.scale.y = 0.8; m4.scale.z = 0.8
            m4.color.r = 1.0; m4.color.g = 0.4; m4.color.b = 0.0; m4.color.a = 1.0
            markers.markers.append(m4)
            # Etiket
            ml2 = Marker()
            ml2.header.frame_id = 'map'; ml2.header.stamp = t
            ml2.ns = 'roket_label'; ml2.id = mid; mid += 1
            ml2.type = Marker.TEXT_VIEW_FACING; ml2.action = Marker.ADD
            ml2.pose.position.x = float(r['x']); ml2.pose.position.y = float(r['y'])
            ml2.pose.position.z = float(r['z']) + 5.0; ml2.pose.orientation.w = 1.0
            ml2.scale.z = 2.5
            ml2.color.r = 1.0; ml2.color.g = 0.5; ml2.color.b = 0.0; ml2.color.a = 1.0
            ml2.text = f'🚀 ROKET #{rid}'
            markers.markers.append(ml2)

        self.marker_pub.publish(markers)

def main(args=None):
    rclpy.init(args=args)
    node = VizNode()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__': main()
