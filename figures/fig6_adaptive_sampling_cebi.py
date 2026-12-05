"""Fig. 6 (uniform against adaptive sparse sampling on CeBi), built to the house
standard. In the manuscript since 2026-11-28 as
paper/fig6_adaptive_sampling_cebi.pdf (commit ab16477 in paper/). Same six panels
as the file it replaced, paper/figure3_ASS.pdf, which was assembled in
Illustrator from six panel PDFs saved by notebooks/Adaptive_sparse_sampling.ipynb
(the cell under the first "Compare the two results"). Writes to figures/out/ only.

  (a) full-grid dI/dV map          (b) the same, 10% uniform mask marked     (c) the same, adaptive mask marked
  (d) Fourier transform of (a)     (e) FT of the reconstruction from (b)     (f) FT of the reconstruction from (c)

This is a simulation: the "measurements" are read off the full-grid map at the
masked pixels, and each reconstruction is BPDN from those pixels alone.

Data: data/2019-07-11-002 LIY local corr new.spy, the drift-corrected cube
(`liy`, 231 x 231 px), middle energy layer (-300 mV), divided by its mean. The
published panel (a) matches this array with correlation 0.99.

Colors of (a) to (c): the same as in the published figure, kept for CeBi on
purpose (2026-11-28) instead of the colormap Figs. 1 and 3 use for BSCCO. The
notebook drew the map with a plain imshow, which means viridis (matplotlib's
default) with limits at the smallest and largest value of the map.

Differences from the Illustrator figure, all deliberate:
  - the masks are seeded (SEED), so the figure is the same on every run. The
    notebook drew them unseeded, so the published masks cannot be regenerated
    and these differ from them point by point;
  - a marked pixel is a sampled pixel. The notebook converted between (x, y)
    and flat indices with x and y swapped and an offset of one, both when
    sampling and when plotting, so its dots sat on the transpose of the pixels
    it sampled, and its sampling cluster was centred about 5 px off the defect;
  - the adaptive mask is a set: a pixel drawn by both the uniform and the
    Gaussian part counts once (the notebook passed it to the solver twice);
  - the reconstruction is Re(F x)/sqrt(n), the inverse of the operator the
    solver was given. The notebook used ifft and flipped both axes, which is the
    same image shifted by one pixel;
  - (d) to (f) share one pair of color limits, tied to the full-grid transform,
    so they can be compared (the notebook scaled each panel to itself);
  - row 0 is at the bottom, as in every other figure (the notebook's plain
    imshow put it at the top);
  - each sampled pixel is one opaque red pixel, painted into the map image
    (the notebook drew round half-transparent dots on top). The red is the
    published figure's. Red on a green image is the pair the lab rules forbid,
    so whether it stays is an open question for Jenny: Q1 in
    revision-tracker/jenny-2026-10-24-response.md. Tried on 2026-11-28 as
    alternatives: white and black pass the gate's red-green check, magenta
    and orange draw a warning;
  - built at 7.0 in with the 231 px arrays embedded as they are;
  - a scale bar per row and colorbars, as in Figs. 1 and 3.

Scale: the raw map is 25 nm over 256 px (the lab's "CeBi - Data summary 2020";
the .spy file carries no header). Drift correction resampled it: the lattice
period is 5.09 px in the raw cube and 5.44 px in the corrected one, so a
corrected pixel is 0.913 Angstrom.
TODO: confirm the scale with Richard. The lattice period then comes out as
4.97 Angstrom, 8% above a/sqrt(2) = 4.60 Angstrom for a = 6.50 Angstrom.

Usage: .venv/bin/python figures/fig6_adaptive_sampling_cebi.py   (about 5 s)
       -> figures/out/fig6_adaptive_sampling_cebi.pdf
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import colormaps
from matplotlib.colors import Normalize, to_rgb
import stmpy
import stmpy.tools as st
from spgl1 import spg_bpdn

from data_bscco import DATA, PartialFourier
import figstyle as fs

SEED = 0
UNIFORM_FRACTION = 0.10                 # (b): uniform mask
SPLIT_UNIFORM = 0.05                    # (c): uniform part of the adaptive mask ...
SPLIT_GAUSS_DRAWS = 0.06                # ... plus this many Gaussian draws; about 5% are distinct pixels
DEFECT_XY = (110, 106)                  # (column, row) of the defect in the array, picked by eye
GAUSS_VAR = 750.0                       # px^2, isotropic: sigma is about 27 px
SIGMA_BPDN = 1e-2                       # ||A x - b||_2 <= SIGMA_BPDN, on a map with mean 1
FT_HALF_VIEW = 60                       # (d)-(f) show +-60 px about the centre of the transform
PX_A = 250.0 / 256 * 5.089 / 5.443      # Angstrom per pixel of the corrected map (see docstring)
MARK = 'r'                              # color of a sampled pixel in (b), (c), as published.
                                        # TODO (Jenny peer review): red on green breaks the lab's
                                        # no red-green rule; Q1 in the response doc asks her.
MAP_CMAP = 'viridis'                    # (a)-(c): the colormap of the published figure (see docstring)

cube = stmpy.load(os.path.join(DATA, '2019-07-11-002 LIY local corr new.spy'), biasOffset=False)
layer = cube.liy[len(cube.en) // 2]
z = layer / np.mean(layer)                                # normalized full-grid map
ny, nx = z.shape
n = z.size
rng = np.random.default_rng(SEED)


def uniform_mask(fraction):
    m = np.zeros(n, dtype=bool)
    m[rng.choice(n, round(n * fraction), replace=False)] = True
    return m.reshape(ny, nx)


def gaussian_mask(draws):
    """Pixels hit by `draws` points from a 2-D Gaussian centred on the defect."""
    xy = np.round(rng.normal(DEFECT_XY, np.sqrt(GAUSS_VAR), size=(draws, 2))).astype(int)
    xy = xy[(xy[:, 0] >= 0) & (xy[:, 0] < nx) & (xy[:, 1] >= 0) & (xy[:, 1] < ny)]
    m = np.zeros((ny, nx), dtype=bool)
    m[xy[:, 1], xy[:, 0]] = True
    return m


def reconstruct(mask):
    """BPDN from the masked pixels of z: min ||x||_1 s.t. ||A x - b||_2 <= sigma,
    with A x = (F x / sqrt(n)) restricted to the mask; returns the image F x / sqrt(n)."""
    idx = np.flatnonzero(mask)
    x, *_ = spg_bpdn(PartialFourier(idx, n), z.ravel()[idx], SIGMA_BPDN, iter_lim=1e5, verbosity=0)
    return np.real(np.fft.fft(x)).reshape(ny, nx) / np.sqrt(n)


mask_u = uniform_mask(UNIFORM_FRACTION)
part_u = uniform_mask(SPLIT_UNIFORM)
part_g = gaussian_mask(round(n * SPLIT_GAUSS_DRAWS))
mask_a = part_u | part_g
print(f'(b) uniform mask : {mask_u.sum()} px = {mask_u.mean():.2%}')
print(f'(c) adaptive mask: {mask_a.sum()} px = {mask_a.mean():.2%}  '
      f'(uniform part {part_u.mean():.2%}, Gaussian part {part_g.mean():.2%}, '
      f'{(part_u & part_g).sum()} px in both)')

maps = [z, z, z]
masks = [None, mask_u, mask_a]
ft = lambda a: st.fft(a, zeroDC=True)
fts = [ft(z), ft(reconstruct(mask_u)), ft(reconstruct(mask_a))]

# (a)-(c) show one array, so they share one pair of limits: its smallest and largest
# value, as the notebook's plain imshow did. fs.shared_clim's mean +/- 5 sigma is
# wider than this map's range and leaves the top of viridis unused.
real_lim = (float(z.min()), float(z.max()))
ft_lim = fs.shared_clim(fts, zero_floor=True, nsigma=3)    # from the whole full-grid transform

fov = nx * PX_A / 10                                      # nm
dq = 2 * np.pi / (nx * PX_A)                              # 1/Angstrom per FT pixel
# The Fourier panels show a window about the centre. It is cut out of the array
# (not zoomed with axis limits) so the PDF holds exactly the pixels on show.
c, k = nx // 2, FT_HALF_VIEW
window = lambda f: f[c - k:c + k + 1, c - k:c + k + 1]
Q_EXTENT = (-(k + 0.5) * dq, (k + 0.5) * dq) * 2

# ---- layout, in inches --------------------------------------------------------
W = fs.WIDTHS['full']
GAP, BAR = 0.05, 0.14                                     # gap between panels, colorbar width
S = (W - 0.04 - 2 * GAP - 0.06 - BAR - 0.04) / 3          # panel side
X = [0.04 + col * (S + GAP) for col in range(3)]
H = 0.20 + 2 * S + 0.07 + 0.04
Y = [0.04 + S + 0.07, 0.04]                               # row bottoms, top row first
fig = fs.new_figure('full', H)
box = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
ax = [[box(X[col], Y[row], S, S) for col in range(3)] for row in range(2)]
cax = [box(X[2] + S + 0.06, Y[row], BAR, S) for row in range(2)]

titles = ['Full Grid', '10% Even', '5% Even + 5% Adaptive Sampling']
for col in range(3):
    if masks[col] is None:
        im_real = fs.image(ax[0][col], maps[col], extent=(0, fov) * 2, cmap=MAP_CMAP,
                           vmin=real_lim[0], vmax=real_lim[1])
    else:
        # One opaque image: the map in its colors, with each sampled pixel repainted.
        # Marks on a separate transparent layer pick up a dark fringe in viewers that
        # smooth images, which shrinks and dulls every mark.
        rgb = colormaps[MAP_CMAP](Normalize(*real_lim)(maps[col]))[..., :3]
        rgb[masks[col]] = to_rgb(MARK)
        fs.image(ax[0][col], rgb, extent=(0, fov) * 2)
    im_ft = fs.image(ax[1][col], window(fts[col]), extent=Q_EXTENT, cmap=stmpy.cm.gray_r,
                     vmin=ft_lim[0], vmax=ft_lim[1])
    ax[0][col].set_title(titles[col], fontweight='bold', pad=3)
    if col == 0:                                          # one bar per row: the row shares a scale
        fs.scalebar(ax[0][col], 5, '5 nm', color='w', size=8.6)
        fs.scalebar(ax[1][col], 1, '1 Å$^{-1}$', color=fs.INK, size=8.6)
    fs.panel_label(ax[0][col], 'abc'[col], on_image=True)
    fs.panel_label(ax[1][col], 'def'[col], on_image=True)

fs.colorbar(im_real, cax[0], labels=('L', 'H'), inset=True)
fs.colorbar(im_ft, cax[1], labels=('0', 'H'), inset=True)

fs.save(fig, 'fig6_adaptive_sampling_cebi')
