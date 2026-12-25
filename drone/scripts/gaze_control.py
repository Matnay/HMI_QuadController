#!/usr/bin/env python
"""Take off, then fly towards the screen quadrant being looked at.

The gaze position is the cursor position, which eViacam moves.
"""
import pyautogui
import rospy
from geometry_msgs.msg import PoseStamped, TwistStamped

from drone.commands import gaze_to_velocity
from drone.offboard import (POSITION_TOPIC, VELOCITY_TOPIC, Offboard,
                            position_setpoint, velocity_setpoint)


def main():
    rospy.init_node('gaze_control')
    altitude = rospy.get_param('~altitude', 4.0)
    speed = rospy.get_param('~speed', 1.0)
    takeoff_time = rospy.get_param('~takeoff_time', 10.0)

    position_pub = rospy.Publisher(POSITION_TOPIC, PoseStamped, queue_size=10)
    velocity_pub = rospy.Publisher(VELOCITY_TOPIC, TwistStamped, queue_size=10)
    width, height = pyautogui.size()
    rate = rospy.Rate(10)

    def climb():
        position_pub.publish(position_setpoint(0, 0, altitude))

    Offboard().engage(climb, rate)
    start = rospy.Time.now()
    while (not rospy.is_shutdown() and
           (rospy.Time.now() - start).to_sec() < takeoff_time):
        climb()
        rate.sleep()

    command = None
    while not rospy.is_shutdown():
        previous = command
        x, y = pyautogui.position()
        command, velocity = gaze_to_velocity(x, y, width, height, speed)
        if command != previous:
            rospy.loginfo('Command: %s', command)
        velocity_pub.publish(velocity_setpoint(velocity))
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
