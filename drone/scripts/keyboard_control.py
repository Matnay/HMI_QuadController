#!/usr/bin/env python
"""Fly from the keyboard, holding position while no key is pressed.

The small pygame window must have focus.
    w/s forward/backward    a/d left/right    q/e up/down
    z/x turn left/right     l   disarm
"""
import pygame
import rospy
from geometry_msgs.msg import PoseStamped, TwistStamped

from drone.commands import HOVER
from drone.offboard import VELOCITY_TOPIC, Offboard, velocity_setpoint

MOVES = (
    (pygame.K_w, (1.0, 0.0, 0.0)),
    (pygame.K_s, (-1.0, 0.0, 0.0)),
    (pygame.K_d, (0.0, -1.0, 0.0)),
    (pygame.K_a, (0.0, 1.0, 0.0)),
    (pygame.K_q, (0.0, 0.0, 2.0)),
    (pygame.K_e, (0.0, 0.0, -0.8)),
)
TURNS = ((pygame.K_z, 0.5), (pygame.K_x, -0.5))


class KeyboardControl(object):
    def __init__(self):
        self.gain = rospy.get_param('~gain', 0.7)
        self.hold_altitude = rospy.get_param('~hold_altitude', 2.0)
        self.position = None
        self.hold_point = None
        self.offboard = Offboard()
        self.publisher = rospy.Publisher(
            VELOCITY_TOPIC, TwistStamped, queue_size=10)
        rospy.Subscriber(
            '/mavros/local_position/pose', PoseStamped, self.pose_cb)

    def pose_cb(self, msg):
        position = msg.pose.position
        self.position = (position.x, position.y, position.z)

    def hold(self):
        """Velocity back to where the last move ended, at the hold altitude."""
        if self.hold_point is None:
            self.hold_point = self.position[:2] + (self.hold_altitude,)
        return tuple(self.gain * (target - current) for target, current
                     in zip(self.hold_point, self.position))

    def command(self, keys):
        """Velocity and yaw rate for the pressed keys."""
        for key, velocity in MOVES:
            if keys[key]:
                self.hold_point = None
                return velocity, 0.0
        for key, yaw_rate in TURNS:
            if keys[key]:
                return self.hold(), yaw_rate
        return self.hold(), 0.0

    def run(self):
        rate = rospy.Rate(20)
        while self.position is None and not rospy.is_shutdown():
            rospy.loginfo_throttle(5, 'Waiting for the local position')
            rate.sleep()
        self.offboard.engage(
            lambda: self.publisher.publish(velocity_setpoint(HOVER)), rate)
        while not rospy.is_shutdown():
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key == pygame.K_l:
                    self.offboard.disarm()
            velocity, yaw_rate = self.command(pygame.key.get_pressed())
            self.publisher.publish(velocity_setpoint(velocity, yaw_rate))
            rate.sleep()


if __name__ == '__main__':
    rospy.init_node('keyboard_control')
    pygame.init()
    pygame.display.set_mode((40, 40))
    try:
        KeyboardControl().run()
    except rospy.ROSInterruptException:
        pass
    finally:
        pygame.quit()
