cmake_minimum_required(VERSION 2.8.3)
project(drone)

find_package(catkin REQUIRED COMPONENTS
  geometry_msgs
  mavros_msgs
  nav_msgs
  rospy
  std_msgs
)

catkin_python_setup()
catkin_package()

catkin_install_python(PROGRAMS
  scripts/arduino_publisher.py
  scripts/bci_control.py
  scripts/bci_simulator.py
  scripts/dronekit_takeoff_land.py
  scripts/eye_tracking.py
  scripts/gaze_control.py
  scripts/kalman_filter.py
  scripts/keyboard_control.py
  scripts/lse_filter.py
  scripts/path_utility.py
  scripts/path_visualizer.py
  scripts/waypoint.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
