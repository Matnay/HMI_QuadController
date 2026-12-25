#!/usr/bin/env python
"""Publish the gaze position, read from the cursor that eViacam moves."""
import pyautogui
import rospy
from std_msgs.msg import Int32, String

from drone.commands import gaze_distance, gaze_quadrant


def main():
    rospy.init_node('eye_tracking')
    x_pub = rospy.Publisher('eye_tracking_data_x', Int32, queue_size=10)
    y_pub = rospy.Publisher('eye_tracking_data_y', Int32, queue_size=10)
    distance_pub = rospy.Publisher('Distance', Int32, queue_size=10)
    quadrant_pub = rospy.Publisher('Quadrant', String, queue_size=10)
    width, height = pyautogui.size()

    rate = rospy.Rate(10)
    while not rospy.is_shutdown():
        x, y = pyautogui.position()
        x_pub.publish(x)
        y_pub.publish(y)
        distance_pub.publish(int(round(gaze_distance(x, y, width, height))))
        quadrant_pub.publish(
            'Quadrant {}'.format(gaze_quadrant(x, y, width, height)))
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
