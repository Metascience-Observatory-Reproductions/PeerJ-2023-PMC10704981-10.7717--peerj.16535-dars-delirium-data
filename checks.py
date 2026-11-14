"""Consistency checks on the data of Wang et al. (2023), PeerJ 11:e16535, that need no generator
(items 6 and 7 read the exported randn values only to count matches at other stream positions).
Run replay.py first: items 7-8 read compare.csv. Numbers printed here are the ones the README cites.
"""
import csv
import math
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / (HERE.name + '.csv'), newline='', encoding='utf-8')))
cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', newline='', encoding='utf-8')))
z = np.array([float(r['randn']) for r in csv.DictReader(open(HERE / 'matlab_randn_seed0.csv'))])
S = {s: [r for r in rows if r['sheet'] == s] for s in ('POD', 'nonPOD')}
N = {s: len(S[s]) for s in S}


def col(sheet, name):
    return np.array([float(r[name]) for r in S[sheet]])


# Tables 1-4 of the paper: mean, SD (POD, non-POD) and the reported t statistic
TABLE = {
    'age': ((78.56, 7.31), (63.31, 2.65), 18.384),
    'BMI (kg/m2)': ((24.79, 1.82), (25.12, 1.94), 0.799),
    'preoperative MMSE score': ((26.45, 1.26), (26.23, 1.38), 0.750),
    'surgical time (min)': ((85.26, 16.25), (84.41, 16.78), 0.236),
    'anesthesia time (min)': ((107.45, 30.56), (105.21, 32.33), 0.324),
    'Intraoperative blood loss(ml)': ((274, 35), (270, 38), 0.495),
    'DARS score': ((23.32, 2.41), (35.18, 5.69), 10.413),
    'length of hospital stay (d)': ((10.89, 1.65), (9.82, 2.11), 0.017),
    'albumin (g/L)': ((33.11, 7.34), (35.69, 6.82), 1.732),
    'hemoglobin (g/L)': ((110.54, 2.37), (111.27, 2.89), 1.205),
    'neutrophil count (×109/L)': ((6.58, 2.13), (6.41, 2.35), 0.341),
}


def pooled_t(m1, s1, n1, m2, s2, n2):
    sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)
    return (m1 - m2) / math.sqrt(sp2 * (1 / n1 + 1 / n2))


print('1. Transcription')
try:
    import openpyxl
    wb = openpyxl.load_workbook(HERE / 'sources' / 'peerj-11-16535-s001.xlsx')
    bad = 0
    n = 0
    for sh in ('POD', 'nonPOD'):
        xl = list(wb[sh].iter_rows(values_only=True))[1:]
        for r, x in zip(S[sh], xl):
            for c, v in zip(list(r)[2:], [''] + list(x)):
                pass
        hdr = [c for c in rows[0].keys()][3:]
        for r, x in zip(S[sh], xl):
            for h, v in zip(hdr, x[1:]):
                n += 1
                if str('' if v is None else v) != r[h] and not (isinstance(v, float) and float(r[h]) == v):
                    bad += 1
    print(f'   {n} cells of the CSV compared with sources/peerj-11-16535-s001.xlsx: {bad} differ')
except Exception as e:                                   # sources/ is not distributed
    print(f'   skipped (sources/peerj-11-16535-s001.xlsx or openpyxl not available: {type(e).__name__})')
print(f'   rows: POD {N["POD"]}, nonPOD {N["nonPOD"]}; the paper states n = 26 and n = 125')

print('2. Table mean +- SD against the statistics of the published rows')
print(f'   {"column":32s} {"group":7s} {"table":>14s} {"rows of the sheet":>20s}')
far = 0
for name, (tp, tn, _) in TABLE.items():
    for g, (m, s) in (('POD', tp), ('nonPOD', tn)):
        v = col(g, name)
        sm, ss = v.mean(), v.std(ddof=1)
        step = 1 if name in ('age', 'preoperative MMSE score', 'DARS score', 'length of hospital stay (d)',
                             'Intraoperative blood loss(ml)') else (0.01 if 'BMI' in name else 0.1)
        differs = abs(sm - m) > step / 2 + 1e-9 or abs(ss - s) > step / 2 + 1e-9
        far += differs
        print(f'   {name:32s} {g:7s} {m:7g} +- {s:<6g} {sm:9.2f} +- {ss:<7.2f}{" differs" if differs else ""}')
print(f'   {far} of 22 group summaries in the tables differ from the mean/SD of the published rows by more than rounding')
zz = z
for g, off, mean, sd in (('POD', 531, 274, 35), ('nonPOD', 833, 270, 38)):
    n = N[g]
    gen = np.sort(mean + sd * zz[off:off + n])
    pub = np.sort(col(g, 'Intraoperative blood loss(ml)'))
    print(f'   blood loss {g}: with the printed integers ({mean}, {sd}) as mean and SD, {int((np.abs(gen - pub) <= 0.05 + 1e-9).sum())} of {n} cells match; '
          f'replay.py uses the two-decimal values that match all')

print('3. t statistics: reported, recomputed from the table summaries, recomputed from the rows (pooled-variance t)')
for name, (tp, tn, t) in TABLE.items():
    a = pooled_t(tp[0], tp[1], N['POD'], tn[0], tn[1], N['nonPOD'])
    b = pooled_t(col('POD', name).mean(), col('POD', name).std(ddof=1), N['POD'],
                 col('nonPOD', name).mean(), col('nonPOD', name).std(ddof=1), N['nonPOD'])
    print(f'   {name:32s} reported {t:7.3f}   table summaries {abs(a):7.3f}   published rows {abs(b):7.3f}')

print('4. Statements in the text against the published rows')
ages = np.concatenate([col('POD', 'age'), col('nonPOD', 'age')])
male = sum(r['gender'] == 'male' for r in rows)
print(f'   text: 151 patients, 84 males and 67 females; sheet: {len(rows)} rows, {male} male, {len(rows) - male} female')
print(f'   text: age range 69-81, mean 73.89 +- 4.56; sheet: range {ages.min():.0f}-{ages.max():.0f}, mean {ages.mean():.2f} +- {ages.std(ddof=1):.2f}')
print(f'   rows with age outside 69-81: {int(((ages < 69) | (ages > 81)).sum())} of {len(ages)}')
pm = (26 * 78.56 + 125 * 63.31) / 151
print(f'   mean age of all 151 implied by Table 1: {pm:.2f}')
print(f'   POD age (sheet): range {col("POD", "age").min():.0f}-{col("POD", "age").max():.0f}; '
      f'nonPOD age: range {col("nonPOD", "age").min():.0f}-{col("nonPOD", "age").max():.0f}')

print('5. Category counts: tables against the sheet (POD, nonPOD)')
TC = {
    'gender': {'male': (14, 69), 'female': (12, 56)},
    'preoperative comorbidities': {'hypertension': (14, 72), 'diabetes': (8, 39), 'hyperlipidemia': (3, 11), 'others': (1, 3)},
    'ASA grade': {'I': (8, 39), 'II': (14, 68), 'III': (4, 18)},
    'postoperative medication': {'antihistamines': (5, 27), 'opioids': (13, 63), 'anticholinergic': (8, 35)},
    'new cardio-and cerebrovascular events': {'cognition impairment': (4, 18), 'stroke': (1, 4), 'new onset atrial fibrillation': (0, 1)},
    'postoperative infection': {'pulmonary': (1, 2), 'wound': (1, 3)},
    'venous thrombosis': {'yes': (1, 3)},
}
nd = 0
for c, cats in TC.items():
    for k, (tp, tn) in cats.items():
        sp = sum(r[c] == k for r in S['POD'])
        sn = sum(r[c] == k for r in S['nonPOD'])
        flag = '' if (sp, sn) == (tp, tn) else '  differs'
        nd += bool(flag)
        print(f'   {c:38s} {k:30s} table ({tp:2d},{tn:3d})  sheet ({sp:2d},{sn:3d}){flag}')
print(f'   {nd} of {sum(len(v) for v in TC.values())} category counts differ')
print('   nonPOD sheet: 27 blank cells in "postoperative medication"; table anticholinergic 35 = sheet 8 + 27 blank cells')

print('6. Specificity of the stream position (match counts at other positions of the first 4,000 draws)')
print('   "elsewhere" = windows that do not overlap the true block; "full" = positions with every cell matching')
BL = [('POD', 'age', 26, 78.56, 7.31, 1, False), ('nonPOD', 'age', 52, 63.31, 2.65, 1, False),
      ('POD', 'BMI (kg/m2)', 177, 24.79, 1.82, .01, True), ('nonPOD', 'BMI (kg/m2)', 203, 25.12, 1.94, .01, True),
      ('POD', 'preoperative MMSE score', 328, 26.45, 1.26, 1, True), ('nonPOD', 'preoperative MMSE score', 354, 26.23, 1.38, 1, True),
      ('POD', 'DARS score', 557, 23.32, 2.41, 1, True), ('nonPOD', 'DARS score', 958, 35.18, 5.69, 1, True),
      ('POD', 'length of hospital stay (d)', 1083, 10.89, 1.65, 1, True), ('nonPOD', 'length of hospital stay (d)', 1109, 9.82, 2.11, 1, True),
      ('POD', 'surgical time (min)', 479, 85.26, 16.25, .1, True), ('nonPOD', 'surgical time (min)', 583, 84.41, 16.78, .1, True)]
print(f'   {"block":42s} {"at its position":>16s} {"best elsewhere":>15s} {"full matches":>13s}')
for g, name, off, m, s, step, srt in BL:
    n = N[g]
    pub = np.sort(col(g, name)) if srt else col(g, name)
    best = (0, None)
    full = []
    for k in range(0, len(z) - n + 1):
        w = m + s * z[k:k + n]
        w = np.sort(w) if srt else w
        hit = int((np.abs(pub - w) <= step / 2 + 1e-9).sum())
        if hit == n:
            full.append(k)
        if k == off:
            here = hit
        elif abs(k - off) >= n and hit > best[0]:
            best = (hit, k)
    print(f'   {g + " " + name:42s} {here:3d} of {n:<3d}       {best[0]:3d} (pos {best[1]})   {full}')

print('7. Anesthesia time: cells equal to a draw of the block (Table 2 mean 107.45/105.21, SD 30.56/32.33)')
for g, off, m, s in (('POD', 505, 107.45, 30.56), ('nonPOD', 708, 105.21, 32.33)):
    n = N[g]
    pub = col(g, 'anesthesia time (min)')
    cnt = []
    for k in range(0, len(z) - n + 1):
        x = m + s * z[k:k + n]
        cnt.append(int(sum(np.min(np.abs(x - p)) <= 0.05 + 1e-9 for p in pub)))
    cnt = np.array(cnt)
    keep = np.array([abs(k - off) >= n for k in range(len(cnt))])
    others = cnt[keep]
    print(f'   {g}: {cnt[off]} of {n} cells at stream position {off}; at the {len(others)} positions whose window does not '
          f'overlap it: max {others.max()}, mean {others.mean():.1f}')
    sur = col(g, 'surgical time (min)')
    d = pub - sur
    print(f'   {g}: anesthesia minus surgical time per row: min {d.min():.1f}, max {d.max():.1f}, mean {d.mean():.1f}; '
          f'anesthesia > surgical in {int((d > 0).sum())} of {n} rows')

print('8. Row order (from compare.csv): rows whose cell holds the draw with the same position as the row')
for g in ('POD', 'nonPOD'):
    for name, off in (('age', None), ('BMI (kg/m2)', None), ('surgical time (min)', None), ('Intraoperative blood loss(ml)', None),
                      ('preoperative MMSE score', None), ('DARS score', None), ('length of hospital stay (d)', None),
                      ('albumin (g/L)', None), ('hemoglobin (g/L)', None), ('neutrophil count (×109/L)', None)):
        pos = [int(r[f'{name}_stream_position']) for r in cmp_rows if r['sheet'] == g]
        base = min(pos)
        same = sum(1 for i, p in enumerate(pos) if p - base == i)
        print(f'   {g:7s} {name:32s} {same:3d} of {len(pos)}')
sp = {g: [(int(r['surgical time (min)_stream_position']), int(r['Intraoperative blood loss(ml)_stream_position']))
          for r in cmp_rows if r['sheet'] == g] for g in ('POD', 'nonPOD')}
for g in sp:
    b1 = {'POD': (479, 531), 'nonPOD': (583, 833)}[g]
    k = sum(1 for a, b in sp[g] if a - b1[0] == b - b1[1])
    print(f'   {g}: rows where the surgical-time cell and the blood-loss cell use the same draw number within their blocks: {k} of {len(sp[g])}')

print('9. Table 5 (logistic regression of POD on age and DARS) against the published rows')
y = np.array([1.0] * N['POD'] + [0.0] * N['nonPOD'])
age = np.concatenate([col('POD', 'age'), col('nonPOD', 'age')])
dars = np.concatenate([col('POD', 'DARS score'), col('nonPOD', 'DARS score')])
X = np.column_stack([np.ones_like(y), age, dars])
b = np.zeros(3)
for _ in range(100):
    p = 1 / (1 + np.exp(-X @ b))
    Wm = p * (1 - p)
    H = X.T @ (X * Wm[:, None])
    step = np.linalg.solve(H, X.T @ (y - p))
    b = b + step
    if np.abs(step).max() < 1e-10:
        break
se = np.sqrt(np.diag(np.linalg.inv(H)))
for nm, i, rep in (('age', 1, (0.246, 0.072, 11.681, 1.279)), ('DARS score', 2, (-0.114, 0.064, 3.189, 0.892))):
    print(f'   {nm:10s} reported beta {rep[0]:7.3f} SE {rep[1]:.3f} Wald {rep[2]:7.3f} OR {rep[3]:.3f} | '
          f'published rows beta {b[i]:7.3f} SE {se[i]:.3f} Wald {(b[i] / se[i]) ** 2:7.3f} OR {math.exp(b[i]):.3f}')
for nm, w in (('age', 11.681), ('DARS score', 3.189)):
    print(f'   Table 5 {nm}: reported p < 0.001; the printed Wald chi-square {w} with 1 d.f. gives p = {math.erfc(math.sqrt(w / 2)):.4f}')
print('   Table 5 DARS 95% CI 0.787~1.011 contains 1, the printed p is "<0.001"')
