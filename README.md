# Reproducing data in "The clinical value of the Duke Anesthesia Resistance Scale in predicting postoperative delirium after hip fracture surgery: a retrospective study" with a random number generator

**Summary**

- 1,510 cells of the supplementary "Raw Data" spreadsheet (10 numeric columns × 151 rows) equal, at the printed precision, `mean + SD*randn` from MATLAB's default generator, `rng(0)`.
- The means and SDs are those printed in Tables 1–4 (blood loss excepted), and the blocks follow one another in one stream.
- The paper presents the spreadsheet as the "raw data" of 151 patients and does not mention simulated values.
- Tables 1–4 print the generator's parameters as group mean ± SD, and the reported t statistics follow from those, not from the spreadsheet rows (17 of 22 group summaries differ from the rows; none of the 11 t statistics equals the one computed from the rows).
- 111 of 151 anesthesia-time cells also equal draws of the same stream; 40 do not.

## Paper

Yaya Wang, Yan’an Jiang, Huajun Fu, Yikang Zhao, Zhao Xu. "The clinical value of the Duke Anesthesia Resistance Scale in predicting postoperative delirium after hip fracture surgery: a retrospective study". *PeerJ* 11:e16535 (2023).
DOI: <https://doi.org/10.7717/peerj.16535> · Europe PMC: <https://europepmc.org/article/PMC/PMC10704981>

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Supplemental Information 1, "Raw Data" (`peerj-11-16535-s001.xlsx`), has sheets `POD` (26 rows) and `nonPOD` (125 rows) of 19 columns each; the repository's CSV transcribes both. The paper says:

- Methods, Collection of clinical data: "Clinical data of the patients were collected via electronic medical records, including (1) baseline characteristics (gender, age, body mass index (BMI), preoperative comorbidities, Mini-Mental State Examination (MMSE) score); (2) surgical details (ASA grade, operation time, time of anesthesia, blood loss intraoperatively)".
- Methods, Study population: "In total, 151 patients were enrolled, including 84 males and 67 females. The range of age was 69–81 years old (mean, 73.89 ± 4.56 years)."
- Additional Information and Declarations, Data Availability: "The raw data is available in the Supplemental File."
- No sentence in the article mentions simulation, random numbers, or synthetic or illustrative values.

## Finding

The recipe, in MATLAB (the stream is MATLAB's default generator):

```matlab
rng(0);                                  % MATLAB default generator, seed 0
z = randn(2187,1);                       % one stream; every block below is a slice of z
                                         % z(k+1) is the draw at 0-based stream position k
% Positions 0-25 and 1562-2061 of the stream are drawn but not used.

% POD sheet (26 rows): mean + SD*z, rounded to the printed precision
age_POD        = round(78.56 + 7.31*z(27:52));                    % age, position 26
BMI_POD        = round(100*(24.79 + 1.82*z(178:203)))/100;        % BMI (kg/m2), position 177
MMSE_POD       = round(26.45 + 1.26*z(329:354));                  % preoperative MMSE score, position 328
surgtime_POD   = round(10*(85.26 + 16.25*z(480:505)))/10;         % surgical time (min), position 479
bloodloss_POD  = round(10*(274.24 + 35.89*z(532:557)))/10;        % Intraoperative blood loss(ml), position 531
DARS_POD       = round(23.32 + 2.41*z(558:583));                  % DARS score, position 557
stay_POD       = round(10.89 + 1.65*z(1084:1109));                % length of hospital stay (d), position 1083
albumin_POD    = round(10*(33.11 + 7.34*z(1235:1260)))/10;        % albumin (g/L), position 1234
hemoglobin_POD = round(10*(110.54 + 2.37*z(1261:1286)))/10;       % hemoglobin (g/L), position 1260
neutrophil_POD = round(10*(6.58 + 2.13*z(1287:1312)))/10;         % neutrophil count (x10^9/L), position 1286

% nonPOD sheet (125 rows)
age_nonPOD        = round(63.31 + 2.65*z(53:177));                % age, position 52
BMI_nonPOD        = round(100*(25.12 + 1.94*z(204:328)))/100;     % BMI (kg/m2), position 203
MMSE_nonPOD       = round(26.23 + 1.38*z(355:479));               % preoperative MMSE score, position 354
surgtime_nonPOD   = round(10*(84.41 + 16.78*z(584:708)))/10;      % surgical time (min), position 583
bloodloss_nonPOD  = round(10*(270.66 + 38.21*z(834:958)))/10;     % Intraoperative blood loss(ml), position 833
DARS_nonPOD       = round(35.18 + 5.69*z(959:1083));              % DARS score, position 958
stay_nonPOD       = round(9.82 + 2.11*z(1110:1234));              % length of hospital stay (d), position 1109
albumin_nonPOD    = round(10*(35.69 + 6.82*z(1313:1437)))/10;     % albumin (g/L), position 1312
hemoglobin_nonPOD = round(10*(111.27 + 2.89*z(1438:1562)))/10;    % hemoglobin (g/L), position 1437
neutrophil_nonPOD = round(10*(6.41 + 2.35*z(2063:2187)))/10;      % neutrophil count (x10^9/L), position 2062

% Age, albumin, hemoglobin and neutrophil count are stored in draw order (sheet row i = draw i).
% The other columns hold the same values in a different row order.
disp([age_POD BMI_POD albumin_POD hemoglobin_POD]);               % first columns of the POD sheet
```

- Each column of each sheet is one block of consecutive `randn` values, `mean + SD*z`, rounded to the printed precision (whole numbers, 0.01 for BMI, 0.1 otherwise). Blocks, by 0-based stream position of the first draw:

| column | POD position | nonPOD position | mean ± SD POD | mean ± SD nonPOD | row order |
|---|---|---|---|---|---|
| age | 26 | 52 | 78.56 ± 7.31 | 63.31 ± 2.65 | draw order |
| BMI (kg/m2) | 177 | 203 | 24.79 ± 1.82 | 25.12 ± 1.94 | reordered |
| preoperative MMSE score | 328 | 354 | 26.45 ± 1.26 | 26.23 ± 1.38 | reordered |
| surgical time (min) | 479 | 583 | 85.26 ± 16.25 | 84.41 ± 16.78 | reordered |
| Intraoperative blood loss(ml) | 531 | 833 | 274.24 ± 35.89 | 270.66 ± 38.21 | reordered |
| DARS score | 557 | 958 | 23.32 ± 2.41 | 35.18 ± 5.69 | reordered |
| length of hospital stay (d) | 1083 | 1109 | 10.89 ± 1.65 | 9.82 ± 2.11 | reordered |
| albumin (g/L) | 1234 | 1312 | 33.11 ± 7.34 | 35.69 ± 6.82 | draw order |
| hemoglobin (g/L) | 1260 | 1437 | 110.54 ± 2.37 | 111.27 ± 2.89 | draw order |
| neutrophil count (×109/L) | 1286 | 2062 | 6.58 ± 2.13 | 6.41 ± 2.35 | draw order |

- Mean and SD are the Table 1–4 values (nothing fitted), except blood loss: the tables print 274 ± 35 and 270 ± 38, which reproduce only 4 of 26 and 1 of 125 cells; the two-decimal values above reproduce all.
- "Reordered": the sheet holds the same draws in a different row order. Each cell is paired with the draw of equal rank in its block (ties in row order); `compare.csv` gives that draw in `_stream_position`.
- Anesthesia time uses Table 2's mean ± SD (107.45 ± 30.56 at position 505 for POD; 105.21 ± 32.33 at 708 for nonPOD) and is reported separately.
- The paper does not say the values were simulated.

`python replay.py` (NumPy plus the exported `randn` values; MATLAB's `randn` has no NumPy equivalent) ends with:

`1510 of 1510 claimed cells reproduced at the printed precision (10 numeric columns x 2 sheets; anesthesia time listed separately)`

`replay.m` runs in MATLAB and Octave and ends with the same `1510 of 1510 …` line.

## Published vs generated values

First rows and last row of each sheet (`row` = spreadsheet row; `draw` = stream position of the draw paired with the cell). `compare.csv` has all columns and rows with exact generated values and differences. Generated values are rounded as printed.

<table>
<tr><th rowspan="2">sheet</th><th rowspan="2">row</th><th colspan="2">age</th><th colspan="3">BMI (kg/m2)</th><th colspan="3">DARS score</th><th colspan="2">albumin (g/L)</th><th colspan="2">hemoglobin (g/L)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>POD</td><td>2</td><td>84</td><td>84</td><td>24.83</td><td>24.83</td><td>193</td><td>24</td><td>24</td><td>582</td><td>26.8</td><td>26.8</td><td>114.7</td><td>114.7</td></tr>
<tr><td>POD</td><td>3</td><td>76</td><td>76</td><td>25.64</td><td>25.64</td><td>197</td><td>22</td><td>22</td><td>581</td><td>25.2</td><td>25.2</td><td>111.1</td><td>111.1</td></tr>
<tr><td>POD</td><td>4</td><td>81</td><td>81</td><td>26.29</td><td>26.29</td><td>195</td><td>27</td><td>27</td><td>568</td><td>32.4</td><td>32.4</td><td>117.0</td><td>117.0</td></tr>
<tr><td colspan="14">…</td></tr>
<tr><td>POD</td><td>27</td><td>79</td><td>79</td><td>27.08</td><td>27.08</td><td>187</td><td>22</td><td>22</td><td>566</td><td>30.4</td><td>30.4</td><td>115.6</td><td>115.6</td></tr>
<tr><td>nonPOD</td><td>2</td><td>60</td><td>60</td><td>25.20</td><td>25.20</td><td>249</td><td>37</td><td>37</td><td>1019</td><td>34.1</td><td>34.1</td><td>113.6</td><td>113.6</td></tr>
<tr><td>nonPOD</td><td>3</td><td>60</td><td>60</td><td>25.80</td><td>25.80</td><td>282</td><td>38</td><td>38</td><td>1056</td><td>39.9</td><td>39.9</td><td>111.5</td><td>111.5</td></tr>
<tr><td>nonPOD</td><td>4</td><td>63</td><td>63</td><td>22.66</td><td>22.66</td><td>316</td><td>37</td><td>37</td><td>1011</td><td>47.2</td><td>47.2</td><td>109.0</td><td>109.0</td></tr>
<tr><td colspan="14">…</td></tr>
<tr><td>nonPOD</td><td>126</td><td>63</td><td>63</td><td>28.23</td><td>28.23</td><td>247</td><td>43</td><td>43</td><td>1031</td><td>29.2</td><td>29.2</td><td>110.6</td><td>110.6</td></tr>
</table>


## Supporting observations (`python checks.py`)

Numbers 1–5 are items 1–5 of the script's output; 6–8 name theirs.

1. **Transcription.** The CSV equals the spreadsheet in all 2,718 cells (26 + 125 rows, as in the paper).
2. **Tables against rows.** 17 of 22 group mean ± SD pairs in Tables 1–4 differ from the rows' mean ± SD by more than rounding, e.g. POD surgical time 85.26 ± 16.25 (Table 2) against 87.45 ± 11.39 (rows); POD albumin 33.11 ± 7.34 against 34.73 ± 6.17.
3. **t statistics.** The reported t equals the pooled-variance t of the table's mean ± SD in 9 of 11 rows (age 18.384, DARS 10.413, albumin 1.732 …); from the rows it is 16.910, 10.525 and 0.611. BMI: 0.799 reported, 0.797 recomputed. Length of stay: reported 0.017 (also printed for ASA grade), 2.433 from the table's summaries.
4. **Text against rows.** The text gives ages 69–81 (mean 73.89 ± 4.56); the rows span 57–89 (mean 65.60 ± 6.83), 130 of 151 outside 69–81 (POD 57–89, nonPOD 57–71). The text counts 84 males and 67 females; the rows and Table 1 give 83 and 68.
5. **Category counts.** 16 of 18 category counts in Tables 1–3 equal the sheets'. Two differ, both nonPOD: anticholinergic 35 in the table, 8 in the sheet (27 cells of that column are blank; 8 + 27 = 35); stroke 4 against 1.
6. **Table 5** (output item 9). Logistic regression of POD on age and DARS in the rows gives β = 0.400 (age) and −0.496 (DARS); Table 5 prints 0.246 and −0.114. Within Table 5, the DARS Wald χ² of 3.189 corresponds to p = 0.074 and its 95% CI 0.787–1.011 contains 1, yet p is printed "<0.001".
7. **The position is specific** (output item 6). Each block matches in full at exactly one stream position of the first 4,000 draws (its own). At positions whose window does not overlap it, the best match is 3–6 of 26 and 9–25 of 125 for age, BMI and surgical time. For the coarse integer columns (MMSE, DARS, hospital stay) other positions reach 21–25 of 26 and 84–121 of 125, so those columns are weaker evidence on their own and rest on their place in the chain.
8. **Row order** (output item 8). Age, albumin, hemoglobin and neutrophil count are in draw order in every row. In the reordered columns at most 3 of 26 (POD) and 4 of 125 (nonPOD) rows hold the draw with the row's own position. In nonPOD, surgical time and blood loss use the same draw number within their blocks in 104 of 125 rows; in POD, in 1 of 26.

## Not explained

- **Anesthesia time.** 14 of 26 (POD) and 97 of 125 (nonPOD) cells equal some draw of the block; at non-overlapping positions at most 4 and 30 do (`checks.py`, item 7 of its output). The other 12 and 28 cells equal no draw. Anesthesia exceeds surgical time in every row, by 3.8–35.4 minutes; a rule keeping it within a window above surgical time could produce this, but it was not tested.
- **Row order** of the reordered columns: not established.
- **Stream gaps.** Positions 0–25 (26 values) and 1562–2061 (500 values) lie inside the chain but match no column. The categorical columns and `num` cannot be tested this way and are not claimed.
- **Blood loss**: the parameters are two-decimal values that reproduce all cells; the paper prints whole numbers.
- **Why** the tables' mean ± SD equal the generator's parameters rather than the statistics of the rows.

## Open checks

- Whether an earlier version of this work (thesis, preprint or conference paper by the authors) has a different table: not searched.
- `replay.m` was run in Octave only (no MATLAB on this machine); its MATLAB branch (`rng(0); randn`, compared with the exported file) is untested here.
- The paper's analysis software is SPSS; no MATLAB use is stated. The t values were recomputed as pooled-variance t statistics; the paper does not name the variant.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- MATLAB's `rng(0)` is MT19937 seeded with 5489. `randn` uses a ziggurat transform that is not reimplemented here; `matlab_randn_seed0.csv` holds the first 4,000 values of `rng(0); randn(4000,1)` from MATLAB R2026b (the first is 0.5377). `mt19937_seed5489_state.txt` lets Octave's `rand` follow MATLAB's `rng(0)` stream (`replay.m` prints the first value, 0.8147).
- Stream positions are 0-based (`z(k+1)` in MATLAB).
- A cell reproduces when |published − generated| ≤ half the printed step (1e-9 slack). `generated` in `compare.csv` is the unrounded `mean + SD*z`.
- `screen/` holds `rngdetect` output for the two sheets, with order-free matching; it reports age, BMI, surgical time, blood loss, albumin, hemoglobin and neutrophil count at the positions above.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | peerj-11-16535-s001.xlsx [POD], column 'age' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 26–51 | — of 26 |
| F1B2 | peerj-11-16535-s001.xlsx [POD], column 'albumin (g/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1234–1259 | — of 26 |
| F1B3 | peerj-11-16535-s001.xlsx [POD], column 'hemoglobin (g/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1260–1285 | — of 26 |
| F1B4 | peerj-11-16535-s001.xlsx [POD], column 'neutrophil count (×109/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1286–1311 | — of 26 |
| F2B1 | peerj-11-16535-s001.xlsx [nonPOD], column 'age' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 52–176 | — of 125 |
| F2B2 | peerj-11-16535-s001.xlsx [nonPOD], column 'albumin (g/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1312–1436 | — of 125 |
| F2B3 | peerj-11-16535-s001.xlsx [nonPOD], column 'hemoglobin (g/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1437–1561 | — of 125 |
| F2B4 | peerj-11-16535-s001.xlsx [nonPOD], column 'neutrophil count (×109/L)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2062–2186 | — of 125 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PeerJ-2023-PMC10704981-10.7717--peerj.16535-dars-delirium-data.csv` | the published spreadsheet (both sheets), transcribed with the paper's column names |
| `replay.py` | regenerates the 10 numeric columns with NumPy and the exported `randn` values; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `matlab_randn_seed0.csv` | first 4,000 values of MATLAB `rng(0); randn(4000,1)` |
| `compare.csv` | published, generated, difference and stream position for every cell |
| `checks.py` | consistency checks |
| `screen/` | `rngdetect` screen output for the two sheets |
| `requirements.txt`, `.gitignore` | `numpy` (`openpyxl` optional); `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This study was supported by the Shaanxi Provincial People’s Hospital Science and Technology Development Incubation Fund (2022YJY-34). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
