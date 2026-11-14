"""Regenerate the numeric columns of the supplementary data of Wang et al. (2023), PeerJ 11:e16535,
and compare every cell with the published value. Writes compare.csv; exits non-zero on any mismatch.

Recipe (MATLAB):  rng(0);  z = randn(2187,1);  column = mean + sd*z(block)   (see README)
MATLAB's randn has no NumPy equivalent (ziggurat transform of the Mersenne Twister stream), so the
first 4,000 values of `rng(0); randn(4000,1)` are read from matlab_randn_seed0.csv (exported from
MATLAB R2026b). replay.m recomputes them under MATLAB itself.

Two kinds of block:
  ordered  row i of the sheet holds draw i of the block.
  sorted   the sheet holds the same draws in a different row order; the k-th smallest published
           value is compared with the k-th smallest generated value (compare.csv lists the stream
           position of the draw each row is paired with).
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / (HERE.name + '.csv')

# sheet, column, 0-based stream position of the block's first draw, mean, sd, printed step, mode.
# mean and sd are the numbers printed in Tables 1-4 of the paper (mean +- SD), except blood loss,
# which the tables print as whole numbers (274 +- 35, 270 +- 38); there the two-decimal values
# below are the roundest ones that reproduce every cell (checks.py, item 2).
BLOCKS = [
    ('POD',    'age',                           26,  78.56,  7.31, 1,    'ordered'),
    ('nonPOD', 'age',                           52,  63.31,  2.65, 1,    'ordered'),
    ('POD',    'BMI (kg/m2)',                  177,  24.79,  1.82, 0.01, 'sorted'),
    ('nonPOD', 'BMI (kg/m2)',                  203,  25.12,  1.94, 0.01, 'sorted'),
    ('POD',    'preoperative MMSE score',      328,  26.45,  1.26, 1,    'sorted'),
    ('nonPOD', 'preoperative MMSE score',      354,  26.23,  1.38, 1,    'sorted'),
    ('POD',    'surgical time (min)',          479,  85.26, 16.25, 0.1,  'sorted'),
    ('POD',    'Intraoperative blood loss(ml)', 531, 274.24, 35.89, 0.1, 'sorted'),
    ('POD',    'DARS score',                   557,  23.32,  2.41, 1,    'sorted'),
    ('nonPOD', 'surgical time (min)',          583,  84.41, 16.78, 0.1,  'sorted'),
    ('nonPOD', 'Intraoperative blood loss(ml)', 833, 270.66, 38.21, 0.1, 'sorted'),
    ('nonPOD', 'DARS score',                   958,  35.18,  5.69, 1,    'sorted'),
    ('POD',    'length of hospital stay (d)', 1083,  10.89,  1.65, 1,    'sorted'),
    ('nonPOD', 'length of hospital stay (d)', 1109,   9.82,  2.11, 1,    'sorted'),
    ('POD',    'albumin (g/L)',               1234,  33.11,  7.34, 0.1,  'ordered'),
    ('POD',    'hemoglobin (g/L)',            1260, 110.54,  2.37, 0.1,  'ordered'),
    ('POD',    'neutrophil count (×109/L)',   1286,   6.58,  2.13, 0.1,  'ordered'),
    ('nonPOD', 'albumin (g/L)',               1312,  35.69,  6.82, 0.1,  'ordered'),
    ('nonPOD', 'hemoglobin (g/L)',            1437, 111.27,  2.89, 0.1,  'ordered'),
    ('nonPOD', 'neutrophil count (×109/L)',   2062,   6.41,  2.35, 0.1,  'ordered'),
]
# Anesthesia time: same recipe with the Table 2 numbers, but only some cells equal a draw.
ANES = 'anesthesia time (min)'
ANES_BLOCKS = {'POD': (505, 107.45, 30.56), 'nonPOD': (708, 105.21, 32.33)}
ANES_STEP = 0.1
COLS = [c for c in dict.fromkeys(b[1] for b in BLOCKS)]
COLS.insert(COLS.index('surgical time (min)') + 1, ANES)
EPS = 1e-9


def read_rows():
    with open(DATA, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def read_randn():
    with open(HERE / 'matlab_randn_seed0.csv', newline='', encoding='utf-8') as f:
        return np.array([float(r['randn']) for r in csv.DictReader(f)])


def main():
    rows = read_rows()
    z = read_randn()
    by_sheet = {s: [r for r in rows if r['sheet'] == s] for s in ('POD', 'nonPOD')}
    cells = {}                                   # (sheet, i, col) -> (published, generated, draw)
    claimed = ok = 0
    per_block = []
    for sheet, col, off, mean, sd, step, mode in BLOCKS:
        rs = by_sheet[sheet]
        n = len(rs)
        pub = np.array([float(r[col]) for r in rs])
        draws = np.arange(off, off + n)
        gen = mean + sd * z[off:off + n]         # exact generator output, before rounding
        if mode == 'sorted':
            rank = np.argsort(pub, kind='stable')          # row indices, smallest published first
            order = np.argsort(gen, kind='stable')         # draw indices, smallest generated first
            g = np.empty(n)
            d = np.empty(n, dtype=int)
            g[rank] = gen[order]
            d[rank] = draws[order]
            gen, draws = g, d
        good = np.abs(pub - gen) <= step / 2 + EPS         # printed value = round(generated, step)
        for i in range(n):
            cells[(sheet, i, col)] = (float(pub[i]), float(gen[i]), int(draws[i]))
        claimed += n
        ok += int(good.sum())
        per_block.append((sheet, col, mode, n, int(good.sum())))

    # anesthesia time: does each published cell equal some draw of the block (at 0.1 min)?
    anes_hit = {}
    for sheet, (off, mean, sd) in ANES_BLOCKS.items():
        rs = by_sheet[sheet]
        n = len(rs)
        x = mean + sd * z[off:off + n]
        hits = 0
        for i, r in enumerate(rs):
            p = float(r[ANES])
            k = int(np.argmin(np.abs(x - p)))
            if abs(p - x[k]) <= ANES_STEP / 2 + EPS:
                cells[(sheet, i, ANES)] = (p, float(x[k]), off + k)
                hits += 1
            else:
                cells[(sheet, i, ANES)] = (p, None, None)
        anes_hit[sheet] = (hits, n)

    # compare.csv
    head = ['sheet', 'sheet_row', 'num']
    for c in COLS:
        head += [f'{c}_published', f'{c}_generated', f'{c}_diff', f'{c}_stream_position']
    with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(head)
        for sheet in ('POD', 'nonPOD'):
            for i, r in enumerate(by_sheet[sheet]):
                line = [sheet, r['sheet_row'], r['num']]
                for c in COLS:
                    p, g, d = cells[(sheet, i, c)]
                    if g is None:
                        line += [repr(p), '', '', '']
                    else:
                        diff = p - g
                        line += [repr(p), repr(g), '0' if diff == 0 else f'{diff:.2e}', d]
                w.writerow(line)

    for sheet, col, mode, n, k in per_block:
        print(f'{sheet:7s} {col:32s} {mode:8s} {k:3d} of {n}')
    for sheet, (h, n) in anes_hit.items():
        print(f'{sheet:7s} {ANES:32s} membership {h:3d} of {n} cells equal a draw (not counted below)')
    print(f'{ok} of {claimed} claimed cells reproduced at the printed precision '
          f'(10 numeric columns x 2 sheets; anesthesia time listed separately)')
    sys.exit(0 if ok == claimed else 1)


if __name__ == '__main__':
    main()
