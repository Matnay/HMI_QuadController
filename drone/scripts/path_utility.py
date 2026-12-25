#!/usr/bin/env python
"""Score how closely a flight follows the reference square.

The utility grows by 1/error at every sample, so a higher score is better.
"""
import rospy
from nav_msgs.msg import Odometry

from drone.square import cross_track_error

MIN_ERROR = 0.001


class PathUtility(object):
    def __init__(self):
        self.position = None
        self.utility = 1.0
        rospy.Subscriber('mavros/local_position/odom', Odometry, self.odom_cb)

    def odom_cb(self, msg):
        self.position = msg.pose.pose.position

    def run(self):
        period = rospy.get_param('~period', 10.0)
        while not rospy.is_shutdown():
            rospy.sleep(period)
            if self.position is None:
                rospy.logwarn('No odometry received yet')
                continue
            error = cross_track_error(self.position.x, self.position.y)
            self.utility += 1.0 / max(error, MIN_ERROR)
            rospy.loginfo('Error: %.3f m, utility: %.3f', error, self.utility)


if __name__ == '__main__':
    rospy.init_node('path_utility')
    try:
        PathUtility().run()
    except rospy.ROSInterruptException:
        pass
