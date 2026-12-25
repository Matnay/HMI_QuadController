#!/usr/bin/env python
"""Take off and land an ArduPilot vehicle on an EEG signal, without ROS.

A reading above the threshold takes off; one below it lands.
"""
from __future__ import print_function

import argparse
import time

import serial
from dronekit import VehicleMode, connect


def arm_and_takeoff(vehicle, altitude):
    print('Arming motors')
    vehicle.mode = VehicleMode('GUIDED')
    time.sleep(2)
    while not vehicle.armed:
        vehicle.armed = True
        time.sleep(2)

    print('Taking off')
    vehicle.simple_takeoff(altitude)
    while True:
        current = vehicle.location.global_relative_frame.alt
        print('Altitude = {:.1f} m'.format(current))
        if current >= altitude - 0.1:
            print('Target altitude reached')
            return
        time.sleep(1)


def land(vehicle):
    print('Landing')
    vehicle.mode = VehicleMode('LAND')
    while vehicle.armed:
        time.sleep(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--eeg-port', default='/dev/ttyACM0')
    parser.add_argument('--vehicle-port', default='/dev/ttyUSB0')
    parser.add_argument('--baud', type=int, default=57600)
    parser.add_argument('--altitude', type=float, default=2.0)
    parser.add_argument('--threshold', type=int, default=100)
    args = parser.parse_args()

    ser = serial.Serial(args.eeg_port, args.baud)
    vehicle = connect(args.vehicle_port, baud=args.baud, wait_ready=True)
    print('Connected')

    flying = False
    while True:
        line = ser.readline().strip()
        try:
            signal = int(line)
        except ValueError:
            print('Ignoring serial line {!r}'.format(line))
            continue
        if signal > args.threshold and not flying:
            arm_and_takeoff(vehicle, args.altitude)
            flying = True
        elif signal < args.threshold and flying:
            land(vehicle)
            flying = False
        else:
            continue
        ser.reset_input_buffer()  # Drop readings queued while moving.
        ser.readline()  # The next line may be incomplete.


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
