#!/usr/bin/env python
"""Smooth integer signals with a least-squares estimate over a window.

`~channels` maps each input topic to its output topic.
"""
import rospy
from std_msgs.msg import Float32, Int32

from drone.filters import LeastSquaresEstimator

DEFAULT_CHANNELS = {
    'forward': 'action_f',
    'backward': 'action_b',
    'left': 'action_l',
    'right': 'action_r',
}


class Channel(object):
    def __init__(self, source, target, window):
        self.source = source
        self.value = 0
        self.estimator = LeastSquaresEstimator(window)
        self.publisher = rospy.Publisher(target, Float32, queue_size=1)
        rospy.Subscriber(source, Int32, self.data_cb)

    def data_cb(self, msg):
        self.value = msg.data

    def step(self):
        estimate = self.estimator.update(self.value)
        rospy.loginfo('LSE estimate, %s: %.2f', self.source, estimate)
        self.publisher.publish(estimate)


def main():
    rospy.init_node('lse')
    window = rospy.get_param('~window', 5)
    channels = [Channel(source, target, window) for source, target
                in rospy.get_param('~channels', DEFAULT_CHANNELS).items()]
    rate = rospy.Rate(2)
    while not rospy.is_shutdown():
        for channel in channels:
            channel.step()
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
