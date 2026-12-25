"""Helpers for flying PX4 in OFFBOARD mode through mavros."""
import rospy
from geometry_msgs.msg import PoseStamped, TwistStamped
from mavros_msgs.msg import State
from mavros_msgs.srv import CommandBool, SetMode

VELOCITY_TOPIC = '/mavros/setpoint_velocity/cmd_vel'
POSITION_TOPIC = '/mavros/setpoint_position/local'


def velocity_setpoint(velocity, yaw_rate=0.0):
    msg = TwistStamped()
    msg.header.stamp = rospy.Time.now()
    msg.twist.linear.x, msg.twist.linear.y, msg.twist.linear.z = velocity
    msg.twist.angular.z = yaw_rate
    return msg


def position_setpoint(x, y, z):
    msg = PoseStamped()
    msg.header.stamp = rospy.Time.now()
    msg.pose.position.x = x
    msg.pose.position.y = y
    msg.pose.position.z = z
    msg.pose.orientation.w = 1.0
    return msg


class Offboard(object):
    """Arms the vehicle and switches it to OFFBOARD mode."""

    RETRY_PERIOD = 5.0

    def __init__(self):
        self.state = State()
        rospy.Subscriber('/mavros/state', State, self._state_cb)
        self._arm = rospy.ServiceProxy('/mavros/cmd/arming', CommandBool)
        self._set_mode = rospy.ServiceProxy('/mavros/set_mode', SetMode)

    def _state_cb(self, msg):
        self.state = msg

    def _call(self, name, service, **kwargs):
        try:
            rospy.loginfo('%s: %s', name, service(**kwargs))
        except rospy.ServiceException as error:
            rospy.logwarn('%s failed: %s', name, error)

    def disarm(self):
        self._call('Disarm', self._arm, value=False)

    def engage(self, send_setpoint, rate):
        """Call `send_setpoint` at `rate` until armed and in OFFBOARD mode.

        PX4 rejects OFFBOARD unless setpoints are already arriving, so they are
        sent for one retry period before the first request. After this returns
        the mode is never requested again, so the pilot can always take over.
        """
        rospy.loginfo('Waiting for the flight controller')
        last_request = rospy.Time.now()
        while not rospy.is_shutdown():
            send_setpoint()
            if self.state.armed and self.state.mode == 'OFFBOARD':
                rospy.loginfo('Armed, in OFFBOARD mode')
                return
            now = rospy.Time.now()
            if (self.state.connected and
                    (now - last_request).to_sec() > self.RETRY_PERIOD):
                if self.state.mode != 'OFFBOARD':
                    self._call('Set OFFBOARD', self._set_mode,
                               custom_mode='OFFBOARD')
                if not self.state.armed:
                    self._call('Arm', self._arm, value=True)
                last_request = now
            rate.sleep()
