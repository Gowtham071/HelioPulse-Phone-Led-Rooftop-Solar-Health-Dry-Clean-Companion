"""Grid-based soiling and localized spot estimator for cropped panel frames.

Works on plain RGB 2D matrices (height x width x 3, values 0..255) so the exact
same math can run inside Python tests or be ported line-for-line to Kotlin/NDK.
"""

from dataclasses import dataclass
from typing import Sequence

RGBGrid = Sequence[Sequence[Sequence[int]]]


@dataclass(frozen=True)
class SoilingReport:
    uniform_haze_pct: float
    spot_cells: tuple[tuple[int, int], ...]
    needs_dry_wipe: bool
    inspect_cell_manually: bool


def _luma(rgb: Sequence[int]) -> float:
    r, g, b = rgb[0], rgb[1], rgb[2]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _warmth(rgb: Sequence[int]) -> float:
    # Red-minus-blue shift picks up dry red/ochre Tamil Nadu terrace dust better
    # than brightness alone when clouds pass overhead.
    return float(rgb[0] - rgb[2])


def score_panel_grid(
    frame: RGBGrid,
    rows: int = 4,
    cols: int = 6,
    clean_baseline_warmth: float = 2.0,
) -> SoilingReport:
    height = len(frame)
    width = len(frame[0]) if height else 0
    if height < rows or width < cols:
        raise ValueError(f"Frame {width}x{height} is smaller than {cols}x{rows} grid")

    cell_h = height // rows
    cell_w = width // cols
    cell_luma: list[list[float]] = []
    warmth_shifts: list[float] = []

    for r_idx in range(rows):
        row_vals: list[float] = []
        for c_idx in range(cols):
            l_sum = 0.0
            w_sum = 0.0
            count = 0
            y0, y1 = r_idx * cell_h, (r_idx + 1) * cell_h
            x0, x1 = c_idx * cell_w, (c_idx + 1) * cell_w
            for y in range(y0, y1):
                for x in range(x0, x1):
                    px = frame[y][x]
                    l_sum += _luma(px)
                    w_sum += _warmth(px)
                    count += 1
            row_vals.append(l_sum / count)
            warmth_shifts.append(max(0.0, (w_sum / count) - clean_baseline_warmth))
        cell_luma.append(row_vals)

    flat_luma = sorted(v for row in cell_luma for v in row)
    median_luma = flat_luma[len(flat_luma) // 2]

    spot_cells: list[tuple[int, int]] = []
    for r_idx in range(rows):
        for c_idx in range(cols):
            # A sharp localized drop (>22% below neighbor median) points to bird
            # droppings, leaf litter, or early junction-box discoloration.
            if median_luma > 10.0 and cell_luma[r_idx][c_idx] < median_luma * 0.78:
                spot_cells.append((r_idx, c_idx))

    avg_warmth = sum(warmth_shifts) / len(warmth_shifts)
    uniform_haze_pct = round(min(100.0, avg_warmth * 2.4), 1)
    needs_dry_wipe = uniform_haze_pct >= 18.0
    inspect_cell_manually = len(spot_cells) >= 1

    return SoilingReport(
        uniform_haze_pct=uniform_haze_pct,
        spot_cells=tuple(spot_cells),
        needs_dry_wipe=needs_dry_wipe,
        inspect_cell_manually=inspect_cell_manually,
    )
