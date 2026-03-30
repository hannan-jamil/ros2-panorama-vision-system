#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class Panorama(Node):
    def __init__(self):
        super().__init__('panorama_node')

        self.bridge = CvBridge()

        self.f = None
        self.b = None
        self.l = None
        self.r = None

        # topics (your confirmed ones)
        self.create_subscription(Image, '/pano_front/image_raw', self.cb_f, 10)
        self.create_subscription(Image, '/pano_left/image_raw', self.cb_l, 10)
        self.create_subscription(Image, '/pano_right/image_raw', self.cb_r, 10)
        self.create_subscription(Image, '/pano_back/image_raw', self.cb_b, 10)

        self.pub = self.create_publisher(Image, '/panorama/full', 10)

        self.get_logger().info("PANORAMA VISIUALIZATION RUNNING")

    # ---- callbacks ----
    def cb_f(self, msg):
        self.f = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def cb_l(self, msg):
        self.l = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def cb_r(self, msg):
        self.r = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def cb_b(self, msg):
        self.b = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        self.process()   # trigger ONLY here

    # ---- warp (fast perspective curvature) ----
    def warp(self, img):
        h, w = img.shape[:2]

        src = np.float32([
            [0, 0],
            [w, 0],
            [0, h],
            [w, h]
        ])

        dst = np.float32([
            [w*0.15, 0],
            [w*0.85, 0],
            [0, h],
            [w, h]
        ])

        M = cv2.getPerspectiveTransform(src, dst)
        return cv2.warpPerspective(img, M, (w, h))

    # ---- blending ----
    def blend(self, a, b, overlap=80):
        return np.hstack((
            a[:, :-overlap],
            cv2.addWeighted(a[:, -overlap:], 0.5, b[:, :overlap], 0.5, 0),
            b[:, overlap:]
        ))

    # ---- main processing ----
    def process(self):
        if any(x is None for x in [self.f, self.b, self.l, self.r]):
            return

        try:
            h, w = self.f.shape[:2]

            # resize
            f = cv2.resize(self.f, (w, h))
            b = cv2.resize(self.b, (w, h))
            l = cv2.resize(self.l, (w, h))
            r = cv2.resize(self.r, (w, h))

            # compress width → bring cameras closer
            scale = 0.6
            new_w = int(w * scale)

            f = cv2.resize(f, (new_w, h))
            b = cv2.resize(b, (new_w, h))
            l = cv2.resize(l, (new_w, h))
            r = cv2.resize(r, (new_w, h))

            # warp (adds curvature)
            f = self.warp(f)
            b = self.warp(b)
            l = self.warp(l)
            r = self.warp(r)

            # stitch
            pano = self.blend(l, f)
            pano = self.blend(pano, r)
            pano = self.blend(pano, b)

            # ---- CROP BLACK EDGES ----
            gray = cv2.cvtColor(pano, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)

            coords = cv2.findNonZero(thresh)
            x, y, w_crop, h_crop = cv2.boundingRect(coords)

            pano = pano[y:y+h_crop, x:x+w_crop]

            # publish
            msg = self.bridge.cv2_to_imgmsg(pano, encoding='bgr8')
            self.pub.publish(msg)

        except Exception as e:
            self.get_logger().error(f"Error: {e}")


def main():
    rclpy.init()
    node = Panorama()
    rclpy.spin(node)


if __name__ == '__main__':
    main()






