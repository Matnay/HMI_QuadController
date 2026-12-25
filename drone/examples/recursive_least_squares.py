#!/usr/bin/env python
"""Batch and recursive least squares, fitting V = R*I + b to five readings."""
from __future__ import print_function

import matplotlib.pyplot as plt
import numpy as np
from numpy.linalg import inv

CURRENT = np.array([0.2, 0.3, 0.4, 0.5, 0.6])
VOLTAGE = np.array([1.23, 1.38, 2.06, 2.47, 3.17])
MEASUREMENT_VARIANCE = 0.0225


def batch_fit(current, voltage):
    H = np.column_stack((current, np.ones_like(current)))
    return inv(H.T.dot(H)).dot(H.T.dot(voltage))


def recursive_fit(current, voltage):
    """Estimates after each measurement, starting from the initial guess."""
    x = np.array([4.0, 0.0])
    P = np.diag([10.0, 0.2])
    history = [x]
    for i, v in zip(current, voltage):
        H = np.array([[i, 1.0]])
        K = P.dot(H.T).dot(inv(H.dot(P).dot(H.T) + MEASUREMENT_VARIANCE))
        x = x + K.dot(v - H.dot(x))
        P = (np.eye(2) - K.dot(H)).dot(P)
        history.append(x)
    return np.array(history)


def main():
    batch = batch_fit(CURRENT, VOLTAGE)
    history = recursive_fit(CURRENT, VOLTAGE)
    print('Batch fit [R, b]:', batch)
    print('Recursive fit [R, b]:', history[-1])

    line = np.arange(0, 0.8, 0.1)
    plt.scatter(CURRENT, VOLTAGE, label='measurements')
    plt.plot(line, batch[0] * line + batch[1], label='batch')
    plt.plot(line, history[-1][0] * line + history[-1][1], label='recursive')
    plt.xlabel('current (A)')
    plt.ylabel('voltage (V)')
    plt.grid(True)
    plt.legend()
    plt.show()


if __name__ == '__main__':
    main()
