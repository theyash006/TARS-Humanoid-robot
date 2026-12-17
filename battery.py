"""2S 18650 Li-ion battery percentage estimator with realistic discharge curve."""

from typing import List, Tuple

# Approximate open-circuit discharge curve for 2S Li-ion (6.0V empty -> 8.4V full)
_CURVE_2S: List[Tuple[float, int]] = [
    (8.40, 100),
    (8.20, 92),
    (8.00, 82),
    (7.80, 70),
    (7.60, 56),
    (7.40, 42),
    (7.20, 28),
    (7.00, 16),
    (6.60, 6),
    (6.00, 0),
]


class BatteryMonitor:
    def __init__(self, battery_cfg: dict):
        self.low_pct = int(battery_cfg.get("low_battery_pct", 15))
        self._last_voltage = 7.8  # Nominal default if no ADC (e.g. ADS1115) is attached

    def read_voltage(self) -> float:
        """Return pack voltage. Replace with ADS1115/divider read when ADC is wired."""
        return self._last_voltage

    def get_percentage(self, voltage: float = None) -> int:
        v = self.read_voltage() if voltage is None else voltage
        if v >= _CURVE_2S[0][0]:
            return 100
        if v <= _CURVE_2S[-1][0]:
            return 0
        for i in range(len(_CURVE_2S) - 1):
            v_hi, p_hi = _CURVE_2S[i]
            v_lo, p_lo = _CURVE_2S[i + 1]
            if v_lo <= v <= v_hi:
                ratio = (v - v_lo) / (v_hi - v_lo)
                return int(round(p_lo + ratio * (p_hi - p_lo)))
        return 0

    def is_low(self) -> bool:
        return self.get_percentage() <= self.low_pct
