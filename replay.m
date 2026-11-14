% Regenerate the numeric columns of the supplementary data of Wang et al. (2023), PeerJ 11:e16535,
% and compare every cell with the published value. Runs in MATLAB and in GNU Octave.
%
% In MATLAB this is the whole recipe:  rng(0);  z = randn(4000,1);  column = mean + sd*z(block).
% It also checks that MATLAB's randn gives the values stored in matlab_randn_seed0.csv.
% Octave's randn uses a different transform from MATLAB's, so there the randn values are read from
% matlab_randn_seed0.csv (exported from MATLAB R2026b). The state file mt19937_seed5489_state.txt
% is the Mersenne Twister state MATLAB's rng(0) starts from (Octave: rand('state', ...) gives
% MATLAB's rand stream; it is not needed for randn here).

here = fileparts(mfilename('fullpath'));
if isempty(here), here = '.'; end
e = dlmread(fullfile(here, 'matlab_randn_seed0.csv'), ',', 1, 0);
if exist('OCTAVE_VERSION', 'builtin')
  z = e(:, 2);
  src = 'Octave: randn values read from matlab_randn_seed0.csv';
  % sanity: the state file puts Octave's rand on MATLAB's rng(0) stream (first rand = 0.814723686...)
  rand('state', load(fullfile(here, 'mt19937_seed5489_state.txt')));
  fprintf('Octave rand after loading the state file: %.9f (MATLAB rng(0); rand gives 0.814723686)\n', rand());
else
  rng(0);
  z = randn(4000, 1);
  fprintf('MATLAB randn equals matlab_randn_seed0.csv: %d\n', isequal(z, e(:, 2)));
  src = 'MATLAB: rng(0); randn';
end

% published values: columns of the transcribed CSV (1 sheet, 2 sheet_row, 3 num, 4 age, 6 BMI,
% 8 MMSE, 10 surgical time, 11 anesthesia time, 12 blood loss, 13 DARS, 14 hospital stay,
% 19 albumin, 20 hemoglobin, 21 neutrophil count)
d = dir(fullfile(here, '*-dars-delirium-data.csv'));
txt = fileread(fullfile(here, d(1).name));
L = regexp(txt, '\r?\n', 'split');
L = L(2:end);
L = L(~cellfun(@isempty, L));
sheet = cell(numel(L), 1);
F = cell(numel(L), 21);
for i = 1:numel(L)
  f = strsplit(L{i}, ',', 'CollapseDelimiters', false);
  F(i, 1:numel(f)) = f;
  sheet{i} = f{1};
end
num = @(c) cellfun(@str2double, F(:, c));

% sheet, column, 0-based stream position, mean, sd, printed step, sorted (1) or ordered (0)
B = {
 'POD',    4,   26,  78.56,  7.31, 1,    0
 'nonPOD', 4,   52,  63.31,  2.65, 1,    0
 'POD',    6,  177,  24.79,  1.82, 0.01, 1
 'nonPOD', 6,  203,  25.12,  1.94, 0.01, 1
 'POD',    8,  328,  26.45,  1.26, 1,    1
 'nonPOD', 8,  354,  26.23,  1.38, 1,    1
 'POD',   10,  479,  85.26, 16.25, 0.1,  1
 'POD',   12,  531, 274.24, 35.89, 0.1,  1
 'POD',   13,  557,  23.32,  2.41, 1,    1
 'nonPOD',10,  583,  84.41, 16.78, 0.1,  1
 'nonPOD',12,  833, 270.66, 38.21, 0.1,  1
 'nonPOD',13,  958,  35.18,  5.69, 1,    1
 'POD',   14, 1083,  10.89,  1.65, 1,    1
 'nonPOD',14, 1109,   9.82,  2.11, 1,    1
 'POD',   19, 1234,  33.11,  7.34, 0.1,  0
 'POD',   20, 1260, 110.54,  2.37, 0.1,  0
 'POD',   21, 1286,   6.58,  2.13, 0.1,  0
 'nonPOD',19, 1312,  35.69,  6.82, 0.1,  0
 'nonPOD',20, 1437, 111.27,  2.89, 0.1,  0
 'nonPOD',21, 2062,   6.41,  2.35, 0.1,  0 };

claimed = 0; ok = 0;
for b = 1:size(B, 1)
  rows = strcmp(sheet, B{b, 1});
  pub = num(B{b, 2}); pub = pub(rows);
  n = numel(pub);
  off = B{b, 3};
  gen = B{b, 4} + B{b, 5} * z(off + 1:off + n);
  if B{b, 7}
    [~, ri] = sort(pub);                 % rows, smallest published first
    gen = sort(gen);
    g = zeros(n, 1); g(ri) = gen; gen = g;
  end
  good = abs(pub - gen) <= B{b, 6} / 2 + 1e-9;
  claimed = claimed + n; ok = ok + sum(good);
end

% anesthesia time (column 11): cells equal to some draw, counted separately
A = {'POD', 505, 107.45, 30.56; 'nonPOD', 708, 105.21, 32.33};
for a = 1:2
  rows = strcmp(sheet, A{a, 1});
  pub = num(11); pub = pub(rows);
  x = A{a, 3} + A{a, 4} * z(A{a, 2} + 1:A{a, 2} + numel(pub));
  h = 0;
  for i = 1:numel(pub)
    h = h + (min(abs(x - pub(i))) <= 0.05 + 1e-9);
  end
  fprintf('%-7s anesthesia time: %d of %d cells equal a draw (not counted below)\n', A{a, 1}, h, numel(pub));
end
fprintf('%d of %d claimed cells reproduced at the printed precision (%s)\n', ok, claimed, src);
