#!/usr/bin/env python
"""Fly on EEG commands received over a serial port.

Each frame is a line holding '@' followed by five integers, one per line: up,
forward, backward, left, right. The first one above the threshold sets the
velocity. With no recent frame the vehicle hovers.
"""
import rospy
import serial
from geometry_msgs.msg import TwistStamped

from drone.commands import HOVER, FrameParser, eeg_to_velocity
from drone.offboard import VELOCITY_TOPIC, Offboard, velocity_setpoint


def main():
    rospy.init_node('mind_control')
    port = rospy.get_param('~port', '/dev/ttyACM0')
    baud = rospy.get_param('~baud', 9600)
    threshold = rospy.get_param('~threshold', 1000)
    timeout = rospy.get_param('~timeout', 1.0)

    ser = serial.Serial(port, baud, timeout=0)
    parser = FrameParser()
    publisher = rospy.Publisher(VELOCITY_TOPIC, TwistStamped, queue_size=10)
    rate = rospy.Rate(10)
    Offboard().engage(lambda: publisher.publish(velocity_setpoint(HOVER)), rate)
    ser.reset_input_buffer()  # Drop commands sent before takeoff.

    command, velocity = 'hover', HOVER
    last_frame = rospy.Time.now()
    while not rospy.is_shutdown():
        previous = command
        frame = parser.feed(ser.read(4096))
        if frame is not None:
            command, velocity = eeg_to_velocity(frame, threshold)
            last_frame = rospy.Time.now()
        elif (rospy.Time.now() - last_frame).to_sec() > timeout:
            command, velocity = 'hover', HOVER
        if command != previous:
            rospy.loginfo('Command: %s', command)
        publisher.publish(velocity_setpoint(velocity))
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
