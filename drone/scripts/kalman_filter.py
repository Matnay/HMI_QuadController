#!/usr/bin/env python
"""Smooth an integer signal with a running mean and a 1-D Kalman filter."""
import rospy
from std_msgs.msg import Float32, Int32

from drone.filters import RunningMean, ScalarKalman


class KalmanNode(object):
    def __init__(self):
        self.value = None
        self.mean = RunningMean(rospy.get_param('~reset_threshold', 10.0))
        self.kalman = ScalarKalman()
        self.publisher = rospy.Publisher(
            rospy.get_param('~output', 'action'), Float32, queue_size=1)
        rospy.Subscriber(
            rospy.get_param('~input', 'forward'), Int32, self.data_cb)

    def data_cb(self, msg):
        self.value = msg.data

    def run(self):
        rate = rospy.Rate(2)
        while not rospy.is_shutdown():
            if self.value is not None:
                self.kalman.predict()
                estimate = self.kalman.update(self.mean.update(self.value))
                rospy.loginfo('Kalman estimate: %.2f', estimate)
                self.publisher.publish(estimate)
            rate.sleep()


if __name__ == '__main__':
    rospy.init_node('kalman')
    try:
        KalmanNode().run()
    except rospy.ROSInterruptException:
        pass
