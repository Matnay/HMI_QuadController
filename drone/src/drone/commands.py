"""Mapping of EEG and gaze input to velocities. No ROS dependency.

Velocities are (x, y, z) in m/s, with +x forward, +y left and +z up.
"""
from __future__ import division

import math

HOVER = (0.0, 0.0, 0.0)

# Velocity for each channel of an EEG frame, in the order they are sent.
EEG_CHANNELS = (
    ('up', (0.0, 0.0, 1.0)),
    ('forward', (0.8, 0.0, 0.0)),
    ('backward', (-0.8, 0.0, 0.0)),
    ('left', (0.0, 0.8, 0.0)),
    ('right', (0.0, -0.8, 0.0)),
)


class FrameParser(object):
    """Collects serial frames: a line holding '@', then one integer per line."""

    def __init__(self, size=len(EEG_CHANNELS)):
        self.size = size
        self.pending = b''
        self.values = None

    def feed(self, data):
        """Add received bytes. Returns the newest complete frame, or None."""
        lines = (self.pending + data).split(b'\n')
        self.pending = lines.pop()
        frame = None
        for line in lines:
            line = line.strip()
            if line == b'@':
                self.values = []
            elif self.values is not None:
                try:
                    self.values.append(int(line))
                except ValueError:
                    self.values = None
                    continue
                if len(self.values) == self.size:
                    frame, self.values = self.values, None
        return frame


def eeg_to_velocity(frame, threshold=1000):
    """Command name and velocity of the first channel above the threshold."""
    for value, (name, velocity) in zip(frame, EEG_CHANNELS):
        if value > threshold:
            return name, velocity
    return 'hover', HOVER


def gaze_to_velocity(x, y, width, height, speed=1.0):
    """Command name and velocity for the screen quadrant being looked at."""
    cx, cy = width / 2, height / 2
    if x == cx or y == cy:
        return 'hover', HOVER
    if x < cx:
        if y < cy:
            return 'forward_left', (speed, speed, 0.0)
        return 'forward_right', (speed, -speed, 0.0)
    if y < cy:
        return 'backward_right', (-speed, -speed, 0.0)
    return 'backward_left', (-speed, speed, 0.0)


def gaze_quadrant(x, y, width, height):
    """Quadrant 1-4, counted counter-clockwise from the top right."""
    right, top = x >= width / 2, y < height / 2
    if top:
        return 1 if right else 2
    return 4 if right else 3


def gaze_distance(x, y, width, height):
    """Distance from the screen centre, as a percentage of the maximum."""
    cx, cy = width / 2, height / 2
    return 100.0 * math.hypot(x - cx, y - cy) / math.hypot(cx, cy)
