"""The reference square that flights are compared with. No ROS dependency."""
from __future__ import division

import math

SIDE = 5.0
ALTITUDE = 2.0
CORNERS = ((0.0, 0.0), (SIDE, 0.0), (SIDE, SIDE), (0.0, SIDE), (0.0, 0.0))


def _distance_to_segment(px, py, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    t = ((px - start[0]) * dx + (py - start[1]) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - start[0] - t * dx, py - start[1] - t * dy)


def cross_track_error(x, y):
    """Horizontal distance from (x, y) to the nearest side of the square."""
    return min(_distance_to_segment(x, y, a, b)
               for a, b in zip(CORNERS, CORNERS[1:]))
