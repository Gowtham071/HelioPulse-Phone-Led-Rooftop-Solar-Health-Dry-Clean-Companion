import unittest

from app.ble_rail import build_frame, crc8_smbus
from app.soiling_vision import score_panel_grid
from app.voice_kwh import parse_spoken_kwh
from app.yield_check import evaluate_output


class HelioPulseTests(unittest.TestCase):
    def test_voice_parser_tamil_and_english(self):
        self.assertEqual(parse_spoken_kwh("நாலு புள்ளி ஆறு"), 4.6)
        self.assertEqual(parse_spoken_kwh("rendu pulli anju"), 2.5)
        self.assertEqual(parse_spoken_kwh("inverter shows 3.15 kWh"), 3.15)
        self.assertIsNone(parse_spoken_kwh("silence"))

    def test_soiling_detects_dust_and_bird_spot(self):
        frame = [[[120, 110, 95] for _ in range(12)] for _ in range(8)]
        # Dark localized patch in bottom-right cell
        for y in range(6, 8):
            for x in range(10, 12):
                frame[y][x] = [40, 38, 36]
        report = score_panel_grid(frame, rows=4, cols=6)
        self.assertTrue(report.needs_dry_wipe)
        self.assertTrue(report.inspect_cell_manually)
        self.assertIn((3, 5), report.spot_cells)

    def test_yield_check_flags_underperforming_array(self):
        verdict = evaluate_output(
            rated_kwp=3.0,
            actual_kw=1.4,
            lux=82000.0,
            lat_deg=10.96,
            day_of_year=348,
            local_solar_hour=13.0,
        )
        self.assertTrue(verdict.recommend_wipe)
        self.assertGreater(verdict.loss_pct, 20.0)

    def test_ble_frame_crc(self):
        frame = build_frame("START", passes=2, seq=7)
        self.assertEqual(len(frame), 5)
        self.assertEqual(frame[4], crc8_smbus(frame[:4]))


if __name__ == "__main__":
    unittest.main()
