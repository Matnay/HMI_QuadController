#!/usr/bin/env python
"""Take off and hold the position given by `~x`, `~y` and `~z`."""
import rospy
from geometry_msgs.msg import PoseStamped

from drone.offboard import POSITION_TOPIC, Offboard, position_setpoint


def main():
    rospy.init_node('waypoint')
    target = (rospy.get_param('~x', 0.0), rospy.get_param('~y', 0.0),
              rospy.get_param('~z', 5.0))
    publisher = rospy.Publisher(POSITION_TOPIC, PoseStamped, queue_size=1)
    rate = rospy.Rate(20)

    def send():
        publisher.publish(position_setpoint(*target))

    Offboard().engage(send, rate)
    while not rospy.is_shutdown():
        send()
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
