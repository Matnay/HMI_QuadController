#!/usr/bin/env python
"""Publish the flown path and the reference square, for display in RViz."""
import rospy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path

from drone.square import ALTITUDE, CORNERS


class PathVisualizer(object):
    def __init__(self):
        self.path = Path()
        self.path_pub = rospy.Publisher('/path', Path, queue_size=10)
        self.square_pub = rospy.Publisher('/path_square', Path, queue_size=10)
        rospy.Subscriber('mavros/local_position/odom', Odometry, self.odom_cb)

    def odom_cb(self, msg):
        pose = PoseStamped()
        pose.header = msg.header
        pose.pose = msg.pose.pose
        self.path.header = msg.header
        self.path.poses.append(pose)
        self.path_pub.publish(self.path)

    def run(self):
        """Draw the square one corner at a time, then keep publishing it."""
        square = Path()
        square.header.frame_id = 'map'
        rate = rospy.Rate(2)
        while not rospy.is_shutdown():
            if len(square.poses) < len(CORNERS):
                pose = PoseStamped()
                pose.header.frame_id = 'map'
                x, y = CORNERS[len(square.poses)]
                pose.pose.position.x = x
                pose.pose.position.y = y
                pose.pose.position.z = ALTITUDE
                pose.pose.orientation.w = 1.0
                square.poses.append(pose)
            square.header.stamp = rospy.Time.now()
            self.square_pub.publish(square)
            rate.sleep()


if __name__ == '__main__':
    rospy.init_node('path_node')
    try:
        PathVisualizer().run()
    except rospy.ROSInterruptException:
        pass
