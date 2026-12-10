"""Compare the continuous SimpleStream signals on the reference time grid."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SIGNALS = (Path(__file__).resolve().parents[1] / "ThermofluidStream/Resources/Reference"
           / "ThermofluidStream/Examples/SimpleStream/comparisonSignals.txt")
# Absolute allowances in K, kg/s and J/kg, plus 0.01% of the reference value.
ABS_TOL = {"heatCapacitor.T": 0.01, "source.outlet.m_flow": 0.0001,
           "thermalConduction.h": 1.0, "thermalConduction.inlet.m_flow": 0.0001}


def trajectories(path, signals):
    mat = loadmat(path, chars_as_strings=False)
    names = ["".join(column).strip(" \x00") for column in mat["name"].T]
    data = mat["data_2"]
    time = data[0].astype(float)
    if not (np.isfinite(time).all() and time[0] == 0 and time[-1] == 100
            and np.all(np.diff(time) >= 0)):
        raise ValueError(f"{path}: invalid or incomplete simulation time grid")
    values = {}
    for signal in signals:
        dataset, index = mat["dataInfo"][:2, names.index(signal)]
        if dataset != 2 or index == 0:
            raise ValueError(f"{path}: expected a trajectory for {signal}")
        values[signal] = np.sign(index) * data[abs(index) - 1]
        if not np.isfinite(values[signal]).all():
            raise ValueError(f"{path}: non-finite {signal}")
    return time, values


def compare(reference, actual):
    time_name, *signals = SIGNALS.read_text().split()
    if time_name != "time" or not signals:
        raise ValueError("Expected time followed by comparison signals")
    times, expected = trajectories(reference, signals)
    sample_times, measured = trajectories(actual, signals)
    failed = False
    for signal in signals:
        observed = np.interp(times, sample_times, measured[signal])
        tolerance = ABS_TOL[signal] + 1e-4 * np.abs(expected[signal])
        ratio = np.abs(observed - expected[signal]) / tolerance
        i = np.argmax(ratio)
        print(f"{signal} at {times[i]:g} s: expected {expected[signal][i]:.9g}, "
              f"got {observed[i]:.9g}, tolerance {tolerance[i]:.4g}")
        failed |= ratio[i] > 1
    return int(failed)


if __name__ == "__main__":
    sys.exit(compare(*sys.argv[1:]))
