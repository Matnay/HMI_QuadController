"""Tests of the ROS-free logic. Run from `drone/` with: python -m pytest test"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from drone.commands import (HOVER, FrameParser, eeg_to_velocity,  # noqa: E402
                            gaze_distance, gaze_quadrant, gaze_to_velocity)
from drone.filters import (LeastSquaresEstimator, RunningMean,  # noqa: E402
                           ScalarKalman)
from drone.square import cross_track_error  # noqa: E402


def test_frame_split_across_reads():
    parser = FrameParser()
    assert parser.feed(b'7\r\n@\r\n1\r\n2\r\n3') is None
    assert parser.feed(b'0\r\n4\r\n5\r\n') == [1, 2, 30, 4, 5]


def test_corrupt_frame_is_dropped():
    parser = FrameParser()
    assert parser.feed(b'@\n1\nx\n3\n4\n5\n6\n') is None
    assert parser.feed(b'@\n1\n2\n@\n5\n4\n3\n2\n1\n') == [5, 4, 3, 2, 1]


@pytest.mark.parametrize('channel, velocity', [
    (0, (0, 0, 1)), (1, (.8, 0, 0)), (2, (-.8, 0, 0)),
    (3, (0, .8, 0)), (4, (0, -.8, 0))])
def test_eeg_channels(channel, velocity):
    frame = [0] * 5
    frame[channel] = 1001
    assert eeg_to_velocity(frame)[1] == velocity


def test_eeg_below_threshold_hovers():
    assert eeg_to_velocity([1000] * 5) == ('hover', HOVER)


@pytest.mark.parametrize('x, y, name, velocity, quadrant', [
    (10, 10, 'forward_left', (1, 1, 0), 2),
    (10, 700, 'forward_right', (1, -1, 0), 3),
    (1300, 10, 'backward_right', (-1, -1, 0), 1),
    (1300, 700, 'backward_left', (-1, 1, 0), 4)])
def test_gaze(x, y, name, velocity, quadrant):
    assert gaze_to_velocity(x, y, 1366, 768) == (name, velocity)
    assert gaze_quadrant(x, y, 1366, 768) == quadrant


def test_gaze_centre():
    assert gaze_to_velocity(683, 384, 1366, 768) == ('hover', HOVER)
    assert gaze_distance(683, 384, 1366, 768) == 0
    assert gaze_distance(0, 0, 1366, 768) == pytest.approx(100)


def test_least_squares_is_window_mean():
    estimator = LeastSquaresEstimator(3)
    for value in (100, 1, 2, 6):
        estimate = estimator.update(value)
    assert estimate == pytest.approx(3)


def test_running_mean_restarts_on_a_step():
    mean = RunningMean(threshold=10)
    assert [mean.update(v) for v in (10, 12, 14)] == [10, 11, 12]
    for _ in range(10):
        value = mean.update(80)
    assert value == pytest.approx(80)


def test_kalman_converges_to_constant():
    kalman = ScalarKalman()
    for _ in range(20):
        kalman.predict()
        kalman.update(60)
    assert kalman.mean == pytest.approx(60, abs=0.1)


@pytest.mark.parametrize('x, y, error', [
    (0, 0, 0), (2.5, 0, 0), (2.5, 1, 1), (4, 2.5, 1), (2.5, 6, 1),
    (-1, 2.5, 1), (8, 9, 5)])
def test_cross_track_error(x, y, error):
    assert cross_track_error(x, y) == pytest.approx(error)
