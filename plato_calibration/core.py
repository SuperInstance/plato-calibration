"""Core calibration: MeasurementTriangle, calibrate, recalibrate, snap."""
import math, time

class CalibrationPoint:
    __slots__ = ('t', 'w', 'label', 'residual')
    def __init__(self, t=0.0, w=0.0, label='', residual=0.0):
        self.t = t; self.w = w; self.label = label; self.residual = residual

class MeasurementTriangle:
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c
    def residual(self):
        m = max(abs(self.a), abs(self.b), abs(self.c))
        return abs(self.a + self.b - self.c) / m if m else 0.0

def calibrate(measurements, snap_threshold=0.01):
    if len(measurements) < 3: return None
    a_t, a_w, _ = measurements[-1]; b_t, b_w, _ = measurements[-2]; c_t, c_w, _ = measurements[-3]
    tr = MeasurementTriangle(a_t, b_t, c_t).residual()
    wr = MeasurementTriangle(a_w, b_w, c_w).residual()
    combined = (tr + wr) / 2.0
    return CalibrationPoint(t=a_t, w=(a_w+b_w+c_w)/3.0, residual=combined) if combined < snap_threshold else None

def recalibrate(calibration, measurement, drift_threshold=0.5):
    if calibration is None: return calibrate([measurement], 0.01)
    td = abs(measurement[0] - calibration.t) / max(abs(calibration.t), 1)
    wd = abs(measurement[1] - calibration.w) / max(abs(calibration.w), 0.1)
    return calibrate([measurement], 0.01) if td + wd > drift_threshold else calibration

def snap(calibration, raw_time, raw_weight, target_time):
    if calibration is None: return {"calibrated_time": raw_time, "snap_offset": 0, "residual": 0}
    return {"calibrated_time": target_time + calibration.t - raw_time,
            "snap_offset": calibration.t - raw_time, "residual": calibration.residual}
