"""Fig. 4 (how the QPI feature SNR is defined), built to the house standard.
In the manuscript since 2026-11-26 as paper/fig4_snr_illustration.pdf. It has the
same two panels as the file it replaced, paper/SNR_Illustration.pdf, which came
from a notebook cell (the one that saves linecut_combined.pdf) plus panel letters
added in Illustrator. Writes to figures/out/ only.

  (a) Fourier transform of the full-grid BSCCO map at -22 mV (the same array as
      Fig. 1(h)), with the linecut and its two windows marked;
  (b) the intensity profile along that linecut, with the same two windows.

The linecut and the windows are imported from snr_bscco.py, the module Fig. 5
computes its numbers with, so this figure shows the cut the metric really uses.

Differences from the notebook figure, all deliberate:
  - built at 3.375 in (one column), so nothing is rescaled in print (the old
    file shrank to 33%, which put its labels at 4 pt);
  - the 250 px transform is embedded as it is, no resampling;
  - the profile is the metric's own. The notebook cell centred its cut on pixel
    (124, 124) instead of the metric's (124.5, 124.5), which changes the sharp
    peaks by up to 20% of the maximum and the SNR from 3.00 to 3.01;
  - the two titles are gone ("GT FT (angle=51.5 deg, width=3)" does not fit a
    one-column panel) and the legend uses the caption's words, "Signal" and
    "Noise", instead of Python slices;
  - a scale bar and a colorbar on (a), as on every other Fourier panel. The
    colorbar is on the left, away from the axis of (b);
  - the profile is plotted in units of the noise floor (the mean of the cut
    over the noise window) instead of the transform's raw numbers, which depend
    on the pixel count and the lock-in units and mean nothing by themselves.
    In these units the signal window averages to the SNR, the quantity on the
    vertical axis of Fig. 5.

"FT intensity" follows the manuscript's wording. The plotted quantity is the
magnitude |F(q)| of the 2-D discrete Fourier transform of the map minus its
mean (stmpy.tools.fft, zeroDC=True), not its square.

The boxes in (a) are drawn 9 px wide so they can be seen; the cut itself
averages over 3 px (snr_bscco.WIDTH).

Data: figures/data_bscco.py (instrument files -> arrays, about 2 s).

Usage: .venv/bin/python figures/fig4_snr_illustration.py  -> figures/out/fig4_snr_illustration.pdf
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib.patches import Polygon
import stmpy
import stmpy.tools as st
import data_bscco
import snr_bscco as snr
import figstyle as fs

FOV_NM = 40.0
BOX_PX = 3 * snr.WIDTH                                   # drawn width of the window boxes in (a)
NOISE_C, SIGNAL_C = 'steelblue', 'red'

ft = st.fft(data_bscco.load()['gt_fA'], zeroDC=True)
N = ft.shape[0]
dq = 2 * np.pi / (FOV_NM * 10)                           # 1/Angstrom per FT pixel
Q_EXTENT = (-(N // 2 + 0.5) * dq, (N // 2 - 0.5) * dq) * 2
to_q = lambda p: (np.asarray(p, dtype=float) - N // 2) * dq   # pixel coordinate -> 1/Angstrom

p0, p1 = snr.linecut_ends(ft.shape)
r, cut = snr.linecut(ft)
windows = [(snr.NOISE, NOISE_C, 'Noise'), (snr.SIGNAL, SIGNAL_C, 'Signal')]

# ---- layout, in inches --------------------------------------------------------
W = fs.WIDTHS['col']
S, BAR = 1.28, 0.13                                      # panel side, colorbar width
H = 0.30 + S + 0.04
fig = fs.new_figure('col', H)
box = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
cax = box(0.03, 0.30, BAR, S)                            # colorbar left of (a), clear of (b)'s axis
ax_im = box(0.03 + BAR + 0.04, 0.30, S, S)
x_plot = 0.03 + BAR + 0.04 + S + 0.33
ax_pl = box(x_plot, 0.30, W - x_plot - 0.10, S)            # room for the last tick label

# ---- (a) the transform, the cut and its windows -------------------------------
lim = fs.shared_clim([ft], zero_floor=True)
im = fs.image(ax_im, ft, extent=Q_EXTENT, cmap=stmpy.cm.gray_r, vmin=lim[0], vmax=lim[1])
ax_im.plot(*zip(to_q(p0), to_q(p1)), color='r', ls='--', lw=0.8)

along = (p1 - p0) / np.linalg.norm(p1 - p0)              # unit vector along the cut
across = np.array([along[1], -along[0]]) * BOX_PX / 2
at = lambda i: p0 + (p1 - p0) * i / (len(r) - 1)         # pixel position of sample i
for win, color, _ in windows:
    i0, i1 = win.indices(len(r))[0], win.indices(len(r))[1] - 1
    corners = [at(i0) + across, at(i0) - across, at(i1) - across, at(i1) + across]
    ax_im.add_patch(Polygon(to_q(corners), closed=True, facecolor=color, edgecolor=color,
                            alpha=0.5, lw=0.5))
ax_im.set_xlim(Q_EXTENT[:2]); ax_im.set_ylim(Q_EXTENT[2:])
# 8.6 pt, as in Figs. 1 and 3, so the superscript is 6 pt. At that size the label
# reaches the Bragg peak above it, so the bar sits 3 pt lower than the default corner.
fs.scalebar(ax_im, 1, '1 Å$^{-1}$', color=fs.INK, size=8.6, anchor=(1.0, -0.035))
fs.colorbar(im, cax, labels=('0', 'H'), inset=True)
fs.panel_label(ax_im, 'a', on_image=True)

# ---- (b) the profile along the cut --------------------------------------------
noise_floor = np.mean(cut[snr.NOISE])
ax_pl.plot(r, cut / noise_floor, color=fs.INK, lw=0.8)
for win, color, name in windows:
    i0, i1 = win.indices(len(r))[0], win.indices(len(r))[1] - 1
    ax_pl.axvspan(r[i0], r[i1], color=color, alpha=0.3, lw=0, label=name)
ax_pl.set_xlabel('Cut position (pixels)')
ax_pl.set_ylabel('FT intensity / noise floor')
ax_pl.set_yticks([0, 20, 40])
# Both axes start exactly at zero (no matplotlib padding): the cut starts at
# sample 0, and a magnitude has nothing below zero to show.
ax_pl.set_xlim(r[0], r[-1]); ax_pl.set_ylim(bottom=0)
ax_pl.legend(loc='upper right', handlelength=1.0, handletextpad=0.5, borderaxespad=0.2)
# The letter sits over the pale noise band; no white backing, which would cut the band.
fs.panel_label(ax_pl, 'b').set_bbox(dict(facecolor='none', edgecolor='none'))

fs.save(fig, 'fig4_snr_illustration')
