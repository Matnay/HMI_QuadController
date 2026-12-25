#!/usr/bin/env python
"""Publish the integers an Arduino prints, one per line, on `arduino_data`."""
import rospy
import serial
from std_msgs.msg import Int32


def main():
    rospy.init_node('serial_monitor')
    port = rospy.get_param('~port', '/dev/ttyUSB0')
    baud = rospy.get_param('~baud', 115200)
    publisher = rospy.Publisher('arduino_data', Int32, queue_size=10)

    ser = serial.Serial(port, baud)
    ser.readline()  # The first line is usually incomplete.
    while not rospy.is_shutdown():
        line = ser.readline().strip()
        try:
            publisher.publish(int(line))
        except ValueError:
            rospy.logwarn('Ignoring serial line %r', line)


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
