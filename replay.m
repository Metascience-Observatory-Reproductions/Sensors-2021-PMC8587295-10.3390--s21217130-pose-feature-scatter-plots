% Regenerate the plotted points of Figures 12 and 13 of Xu et al., Sensors 21(21), 7130 (2021), and
% compare them with the points read out of the article PDF (extract_figure_points.py).
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default') of that kind, so the same Mersenne Twister state is
% loaded from mt19937_seed5489_state.txt; the first two draws are then 0.8147 and 0.9058.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(905, 1);                         % draws 0-904 (index 1 = draw 0)

lo_x = [0.45 -2.00 0.13 -0.22 3.8];  hi_x = [2.03 -0.42 0.16 1.6 8.2];
lo_y = [60.34 61.48 89 175 175];     hi_y = [71.02 71.45 110 221 221];
tol_x = 1e-4;  tol_y = 1e-3;
gx = zeros(30, 5);  gy = zeros(30, 5);
for c = 1:5
  a = 5 + 180*(c-1);                      % first draw of the class block (0-based)
  gx(:, c) = lo_x(c) + (hi_x(c) - lo_x(c))*u(a+1:a+30);        % first feature, plotted on x
  gy(:, c) = lo_y(c) + (hi_y(c) - lo_y(c))*u(a+31:a+60);       % second feature, plotted on y
end

fid = fopen('Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv');
fgetl(fid);
C = textscan(fid, '%s %s %s %s %f %f %f %f %f %f %f', 'Delimiter', ',');
fclose(fid);
fig = C{1};  pan = C{2};  mx = C{10};  my = C{11};
key = strcat(fig, '|', pan);
keys = unique(key);
found = 0;  total = 0;  worst_x = 0;  worst_y = 0;
for p = 1:numel(keys)
  sel = strcmp(key, keys{p});
  X = mx(sel);  Y = my(sel);
  for c = 1:5
    for k = 1:30
      d = ((X - gx(k, c))/tol_x).^2 + ((Y - gy(k, c))/tol_y).^2;
      [~, j] = min(d);
      dx = X(j) - gx(k, c);  dy = Y(j) - gy(k, c);
      total = total + 2;
      if abs(dx) <= tol_x && abs(dy) <= tol_y
        found = found + 2;
      end
      worst_x = max(worst_x, abs(dx));  worst_y = max(worst_y, abs(dy));
    end
  end
end
fprintf('first draws: %.4f %.4f\n', u(1), u(2));
fprintf('largest |published - generated|: x %.1e, y %.1e axis units\n', worst_x, worst_y);
fprintf('%d of %d plotted values reproduced within %g (x) and %g (y) axis units\n', found, total, tol_x, tol_y);
