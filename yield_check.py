"""Expected vs. actual rooftop solar output using phone sensor readings."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class YieldVerdict:
    expected_kw: float
    actual_kw: float
    loss_pct: float
    recommend_wipe: bool


def solar_elevation_deg(lat_deg: float, day_of_year: int, local_solar_hour: float) -> float:
    decl = math.radians(23.44 * math.sin(math.radians((360.0 / 365.0) * (day_of_year - 81))))
    lat = math.radians(lat_deg)
    hour_angle = math.radians(15.0 * (local_solar_hour - 12.0))
    sin_alt = (
        math.sin(lat) * math.sin(decl)
        + math.cos(lat) * math.cos(decl) * math.cos(hour_angle)
    )
    sin_alt = max(-1.0, min(1.0, sin_alt))
    return math.degrees(math.asin(sin_alt))


def evaluate_output(
    rated_kwp: float,
    actual_kw: float,
    lux: float,
    lat_deg: float,
    day_of_year: int,
    local_solar_hour: float,
    ambient_temp_c: float = 34.0,
) -> YieldVerdict:
    alt = solar_elevation_deg(lat_deg, day_of_year, local_solar_hour)
    if alt <= 8.0 or lux < 8000.0:
        return YieldVerdict(expected_kw=0.0, actual_kw=actual_kw, loss_pct=0.0, recommend_wipe=False)

    # Phone ambient light sensors saturate near ~100k lux in direct noon sun.
    irradiance_ratio = min(1.05, lux / 95000.0)
    cell_temp_c = ambient_temp_c + 24.0 * irradiance_ratio
    temp_factor = max(0.76, 1.0 - 0.004 * (cell_temp_c - 25.0))
    expected = round(rated_kwp * irradiance_ratio * temp_factor * 0.88, 2)

    if expected <= 0.05:
        return YieldVerdict(expected_kw=expected, actual_kw=actual_kw, loss_pct=0.0, recommend_wipe=False)

    loss_pct = round(max(0.0, (1.0 - (actual_kw / expected)) * 100.0), 1)
    return YieldVerdict(
        expected_kw=expected,
        actual_kw=round(actual_kw, 2),
        loss_pct=loss_pct,
        recommend_wipe=loss_pct >= 14.0,
    )
