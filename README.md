# BCI and Eye-Tracking Quadcopter Controller

Fly a quadcopter with EEG commands and eye tracking, on ROS and PX4.

![Quadcopter flying in a Gazebo warehouse](docs/images/gazebo_drone.png)

- **EEG:** an Emotiv headset feeds Node-RED, which drives an Arduino. The Arduino sends the commands over serial.
- **Eye tracking:** [eViacam](https://eviacam.crea-si.com/) moves the cursor, and the quadrant it is in sets the direction.
- **Filtering:** least-squares and Kalman filters smooth the noisy command signals.

EEG and gaze control currently run as separate nodes. Fusing them with an Extended Kalman Filter is the goal, and is not implemented yet.

## Layout

| Path | Contents |
| --- | --- |
| `drone/` | The ROS package |
| `drone/scripts/` | Nodes |
| `drone/src/drone/` | Code shared by the nodes |
| `drone/test/` | Tests that need no ROS |
| `drone/examples/` | Standalone least-squares example |
| `node_red/flows.json` | Emotiv to Arduino flow; set your own profile name and serial port |
| `legacy/` | Compiled file kept from an earlier version |

## Setup

The project targets Ubuntu 16.04, ROS Kinetic and PX4 v1.8.0.

1. Install the dependencies:

   ```bash
   sudo apt install ros-kinetic-mavros ros-kinetic-mavros-extras \
       python-catkin-tools python-numpy python-serial python-pygame python-pip eviacam
   sudo /opt/ros/kinetic/lib/mavros/install_geographiclib_datasets.sh
   pip install pyautogui
   ```

2. Build PX4 for simulation, after installing [its toolchain](https://docs.px4.io/):

   ```bash
   git clone --recursive --branch v1.8.0 https://github.com/PX4/Firmware.git ~/Firmware
   cd ~/Firmware
   make posix_sitl_default gazebo
   ```

3. Build this package:

   ```bash
   mkdir -p ~/catkin_ws/src
   cd ~/catkin_ws/src
   git clone https://github.com/Matnay/BCI-Eye-Tracking-Quadcopter-Controller.git
   cd ~/catkin_ws
   catkin build
   ```

4. Add these lines to `~/.bashrc`, then open a new terminal:

   ```bash
   source ~/catkin_ws/devel/setup.bash
   source ~/Firmware/Tools/setup_gazebo.bash ~/Firmware ~/Firmware/build/posix_sitl_default
   export ROS_PACKAGE_PATH=$ROS_PACKAGE_PATH:~/Firmware:~/Firmware/Tools/sitl_gazebo
   ```

## Usage

Start the simulator, then run a control node in another terminal:

```bash
roslaunch px4 mavros_posix_sitl.launch
rosrun drone keyboard_control.py
```

Run one control node at a time. **Each one arms the vehicle and takes control as soon as it starts**, so try it in simulation first. Switch out of OFFBOARD mode to take over; the nodes do not switch back.

| Control node | Purpose | Parameters |
| --- | --- | --- |
| `keyboard_control.py` | Fly with the keyboard: `w a s d`, `q`/`e` up/down, `z`/`x` turn, `l` disarm | `~gain`, `~hold_altitude` |
| `gaze_control.py` | Take off, then follow the gaze | `~altitude`, `~speed`, `~takeoff_time` |
| `bci_control.py` | Fly on EEG commands from the Arduino | `~port`, `~baud`, `~threshold`, `~timeout` |
| `waypoint.py` | Take off and hold a position | `~x`, `~y`, `~z` |
| `dronekit_takeoff_land.py` | Take off and land an ArduPilot vehicle on an EEG signal, without ROS; needs `pip install dronekit` | See `--help` |

| Other node | Purpose | Parameters |
| --- | --- | --- |
| `bci_simulator.py` | Publish fake EEG signals for a square flight | `~noise`, `~duration` |
| `lse_filter.py` | Smooth signals with least squares | `~window`, `~channels` |
| `kalman_filter.py` | Smooth one signal with a Kalman filter | `~input`, `~output`, `~reset_threshold` |
| `eye_tracking.py` | Publish the gaze position, quadrant and distance from the centre | |
| `arduino_publisher.py` | Publish integers read from an Arduino | `~port`, `~baud` |
| `path_visualizer.py` | Publish the flown path and a reference square for RViz | |
| `path_utility.py` | Score a flight against the reference square | `~period` |

Set parameters on the command line, for example `rosrun drone waypoint.py _x:=2 _z:=3`.

The gaze directions are:

| | Left of screen | Right of screen |
| --- | --- | --- |
| **Top** | Forward left | Backward right |
| **Bottom** | Forward right | Backward left |

## Tests

```bash
cd drone
python -m pytest test
```

## Future work

- Fuse EEG and gaze commands with an Extended Kalman Filter.
- Train a deep-learning classifier for more robust EEG commands.
