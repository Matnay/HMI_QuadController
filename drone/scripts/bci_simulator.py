#!/usr/bin/env python
"""Publish fake EEG signals that fly a square: up, four sides, land.

The active command is high and the others are low, with noise unless `~noise`
is false.
"""
from random import randint

import rospy
from std_msgs.msg import Int32

SEQUENCE = ('gain', 'forward', 'right', 'backward', 'left', 'land')


def signal(active, noise):
    if noise:
        return randint(50, 80) if active else randint(1, 15)
    return 80 if active else 0


def main():
    rospy.init_node('bci_simulator')
    noise = rospy.get_param('~noise', True)
    duration = rospy.get_param('~duration', 5.0)
    publishers = {name: rospy.Publisher(name, Int32, queue_size=10)
                  for name in SEQUENCE}
    rate = rospy.Rate(10)
    while not rospy.is_shutdown():
        for command in SEQUENCE:
            rospy.loginfo('Command: %s', command)
            start = rospy.Time.now()
            while (not rospy.is_shutdown() and
                   (rospy.Time.now() - start).to_sec() < duration):
                for name, publisher in publishers.items():
                    publisher.publish(signal(name == command, noise))
                rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
