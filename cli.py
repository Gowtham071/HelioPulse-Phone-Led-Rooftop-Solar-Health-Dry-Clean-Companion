"""Local CLI entry point mirroring the Android on-device workflow."""

import argparse
import sqlite3
import time

from app.ble_rail import build_frame
from app.voice_kwh import parse_spoken_kwh
from app.yield_check import evaluate_output


def log_check(db_path: str, actual_kw: float, expected_kw: float, loss_pct: float, triggered: bool) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checks (
                ts INTEGER NOT NULL,
                actual_kw REAL NOT NULL,
                expected_kw REAL NOT NULL,
                loss_pct REAL NOT NULL,
                wipe_triggered INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            "INSERT INTO checks (ts, actual_kw, expected_kw, loss_pct, wipe_triggered) VALUES (?, ?, ?, ?, ?)",
            (int(time.time()), actual_kw, expected_kw, loss_pct, int(triggered)),
        )
        conn.commit()
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="HelioPulse local rooftop solar check")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--kwp", type=float, required=True)
    parser.add_argument("--lux", type=float, required=True)
    parser.add_argument("--voice", type=str, required=True)
    parser.add_argument("--day", type=int, required=True)
    parser.add_argument("--hour", type=float, required=True)
    parser.add_argument("--db", type=str, default="heliopulse_local.db")
    args = parser.parse_args()

    actual = parse_spoken_kwh(args.voice)
    if actual is None:
        raise SystemExit(f"Could not parse inverter reading from: {args.voice!r}")

    verdict = evaluate_output(
        rated_kwp=args.kwp,
        actual_kw=actual,
        lux=args.lux,
        lat_deg=args.lat,
        day_of_year=args.day,
        local_solar_hour=args.hour,
    )
    log_check(args.db, verdict.actual_kw, verdict.expected_kw, verdict.loss_pct, verdict.recommend_wipe)

    print(f"Location: {args.lat:.2f}, {args.lon:.2f}")
    print(f"Actual: {verdict.actual_kw:.2f} kW | Expected: {verdict.expected_kw:.2f} kW | Loss: {verdict.loss_pct:.1f}%")
    if verdict.recommend_wipe:
        frame = build_frame("START", passes=2, seq=1)
        print(f"BLE frame queued (dry wipe x2): {frame.hex().upper()}")
    else:
        print("No dry wipe needed right now.")


if __name__ == "__main__":
    main()
