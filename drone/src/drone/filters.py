"""Filters for noisy scalar command signals. No ROS dependency."""
from __future__ import division

from collections import deque

import numpy as np


class LeastSquaresEstimator(object):
    """Least-squares estimate of a constant from the last `window` samples."""

    def __init__(self, window=5):
        self.samples = deque([0.0] * window, maxlen=window)
        self.H = np.ones((window, 1))

    def update(self, value):
        self.samples.append(float(value))
        y = np.array(self.samples).reshape(-1, 1)
        estimate = np.linalg.inv(self.H.T.dot(self.H)).dot(self.H.T.dot(y))
        return float(estimate[0, 0])


class RunningMean(object):
    """Mean of all samples, restarted when it drifts more than `threshold`
    from the value it was last restarted at."""

    def __init__(self, threshold=10.0):
        self.threshold = threshold
        self.reference = None
        self._restart(0.0)
        self.count = 0

    def _restart(self, value):
        self.reference = value
        self.total = value
        self.count = 1

    def update(self, value):
        value = float(value)
        if self.count == 0:
            self._restart(value)
        else:
            self.total += value
            self.count += 1
            if abs(self.total / self.count - self.reference) > self.threshold:
                self._restart(value)
        return self.total / self.count


class ScalarKalman(object):
    """One-dimensional Kalman filter."""

    def __init__(self, mean=0.0, variance=10.0,
                 measurement_variance=0.1, motion_variance=2.0):
        self.mean = float(mean)
        self.variance = float(variance)
        self.measurement_variance = float(measurement_variance)
        self.motion_variance = float(motion_variance)

    def predict(self, motion=0.0):
        self.mean += motion
        self.variance += self.motion_variance
        return self.mean

    def update(self, measurement):
        gain = self.variance / (self.variance + self.measurement_variance)
        self.mean += gain * (measurement - self.mean)
        self.variance *= 1.0 - gain
        return self.mean
