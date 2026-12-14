# HelioPulse

Phone-first companion for rooftop solar upkeep without climbing onto hot sheets or paying for cloud gateways. Stand near the terrace edge, scan the array with your phone camera, read out the inverter kWh value in Tamil or English, and trigger a dry-cleaning rail over BLE only when dust actually costs you generation.

Built by Gowtham S (`Gowtham071`) for the Smart Living track (iQOO Builders Cup).

## What is in here

- `app/soiling_vision.py` — Lightweight HSV/LAB grid scorer that splits a cropped panel frame into cells, masks sky/frame borders, and flags uneven dark spots (bird droppings / leaf shade) separately from uniform dust haze.
- `app/voice_kwh.py` — Parses spoken English and transliterated/script Tamil inverter readings (for example `"4.6 kWh"`, `"நாலு புள்ளி ஆறு யூனிட்"`, `"naalu pulli aaru"`).
- `app/yield_check.py` — Compares logged output against clear-sky geometry (solar elevation from latitude, day-of-year, local hour) scaled by ambient lux sensor reading and temperature derating.
- `app/ble_rail.py` — Framing, CRC-8 check, and dry-run transport for a low-cost ESP32 linear wiper rail (`START`, `PARK`, `STATUS`).
- `app/cli.py` — Local runner storing logs in SQLite (`heliopulse_local.db`) so nothing leaves the phone.
- `firmware/esp32_wiper_rail.ino` — Matching ESP32 BLE GATT sketch with limit-switch stops and stall-current cutoff.
- `tests/test_heliopulse.py` — Unit tests using Python's standard library (`unittest`).

## Quick run

```bash
python3 -m unittest discover -s tests -v
python3 -m app.cli --lat 10.96 --lon 78.08 --kwp 3.0 --lux 78000 --voice "நாலு புள்ளி ரெண்டு" --hour 13.5 --day 348
```

No third-party packages are needed for the core CLI and tests.
