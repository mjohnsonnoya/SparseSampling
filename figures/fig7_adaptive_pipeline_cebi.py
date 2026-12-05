"""Fig. 7 (how the adaptive sampling mask is built from a CeBi topography), built
to the house standard. In the manuscript since 2026-11-28 as
paper/fig7_adaptive_pipeline_cebi.pdf (commit 8ab613b in paper/). Same six panels
as the file it replaced, paper/figure_ASS_pipeline_cebi_topo.pdf, which
figures/obsolete/fig_ASS_pipeline_cebi.py made (its "lowpass" mode on this
topography, with --paper). Writes to figures/out/ only.

  (a) topography                       (b) its Fourier transform, with the two scales of the band-pass filter
  (c) band-pass filtered topography    (d) the same, with the defect sites marked
  (e) probability mask                 (f) topography with the 5% uniform and the 5% adaptive points

The pipeline is the old script's, line for line and with the same seed, so the
defect sites, the mask and every sampled point are the old figure's (compared
array by array on 2026-11-28):
  band-pass  Gaussian smoothing (LP_SIGMA) minus a wide Gaussian background
             (BG_SIGMA), which removes the lattice and the slow height
             variation; then the median of each scan row is removed, which
             removes tip-change streaks;
  sites      connected regions that deviate by more than Z_THRESH robust
             standard deviations (from the median absolute deviation), one site
             per region at its weighted centre. Regions under MIN_PX pixels,
             within 2 LP_SIGMA of the frame, or MAX_ASPECT times longer along
             the scan line than across it are dropped, and sites closer than
             MERGE_NM merge into the strongest one;
  mask       one Gaussian per site, radius and height set by the site's
             deviation, saturating at 3 Z_THRESH; divided by its maximum;
  points     5% of the pixels uniformly at random, plus as many again drawn
             from the mask by rejection sampling.

Differences from the old figure, each one required by the lab's figure rules:
  - text is embedded as TrueType Arial (the old file had Type 3 fonts);
  - the 256 px arrays are embedded as they are. The old script drew every image
    with rasterized=True, which resampled them to 300 px;
  - no text under 6 pt: the legend in (f) was 4 pt;
  - a scale bar on (a), which (c) to (f) share, and one on (b);
  - the sampled points in (f) are vector dots (they were part of a raster).
Kept as they were: the titles, viridis on the five real-space panels with each
panel on its own limits (smallest to largest value), and the red marks. Red on
green is the pair the lab rules forbid; Q1 in
revision-tracker/jenny-2026-10-24-response.md asks Jenny about it for Fig. 6.

Colorbars: none, as in the old figure. This departs from the lab's colorbar rule
on purpose; the reason is in the comment beside COLORBARS below.

Scale: 50 nm over 256 px, read from the .sxm header.

Usage: .venv/bin/python figures/fig7_adaptive_pipeline_cebi.py   (about 3 s)
       -> figures/out/fig7_adaptive_pipeline_cebi.pdf
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter, label, center_of_mass
import stmpy
import stmpy.tools as st

from data_bscco import DATA
import figstyle as fs

SXM = os.path.join(DATA, 'CeBi_2019_raw', '2019-07-15', '2019-07-15_CeBi_00017.sxm')
SEED = 0
LP_SIGMA = 2.0      # px, small-scale Gaussian smoothing
BG_SIGMA = 15.0     # px, large-scale background that is removed
Z_THRESH = 5.0      # robust standard deviations a pixel must deviate by to count as defect
MIN_PX = 4          # smallest region kept (drops single-pixel noise)
MAX_ASPECT = 3.0    # regions longer than this along the fast-scan axis are streaks
MERGE_NM = 2.0      # sites closer than this merge into one (a defect's core and its ring)
FRACTION = 0.05     # share of the pixels in each of the two parts of the mask
MAP_CMAP = 'viridis'    # the CeBi colormap, as in Fig. 6

# Colorbars: none, on purpose (Marcos, 2026-11-28). The lab rule is a colorbar on each
# image, but this figure shows a method: no statement in the text or the caption rests
# on a value read from a panel, and every threshold in the caption is relative (robust
# standard deviations), so bars would add ink that nothing uses and take attention from
# the steps. The scale bars stay, because the filter is defined by two lengths.
#
# To put bars back, list panels here. Each bar is drawn under its panel at the panel's
# full width, with two entries written inside its ends:
#   'pm'          numbers at the two ends, in picometres. Heights only: a, c, d, f.
#   ('L', 'H')    two words of your choice, for a scale that is relative.
# (f) shows the array of (a) and (d) the array of (c), so one bar can serve both.
COLORBARS = {}

# ---- data ---------------------------------------------------------------------
d = stmpy.load(SXM)
z = st.lineSubtract(d.Z, 1)                                # height in metres, a line removed per row
z_test = (z - z.min()) / (z.max() - z.min()) + 0.5         # what the pipeline runs on: positive, of order 1
L_NM = float(np.ravel(d.header['scan_range'])[0]) * 1e9
nx, ny = z_test.shape
assert nx == ny, 'the layout and the Fourier axes assume a square map'
TO_PM = (z.max() - z.min()) * 1e12                         # one unit of z_test, in pm
MERGE_PX = MERGE_NM * nx / L_NM

# ---- (b) Fourier transform ----------------------------------------------------
z_ft = st.fft(z_test, zeroDC=True)

# ---- (c) band-pass, (d) defect sites ------------------------------------------
z_masked = gaussian_filter(z_test, LP_SIGMA) - gaussian_filter(z_test, BG_SIGMA)
z_masked = z_masked - np.median(z_masked, axis=1, keepdims=True)
sig = 1.4826 * np.median(np.abs(z_masked - np.median(z_masked)))    # robust sigma (MAD)
zmap = (z_masked - np.median(z_masked)) / sig
lab, ncomp = label(np.abs(zmap) > Z_THRESH)
edge = 2 * LP_SIGMA
sites, zpk = [], []
for i in range(1, ncomp + 1):
    m = lab == i
    if m.sum() < MIN_PX:
        continue
    cy, cx = center_of_mass(np.abs(zmap), lab, i)
    if not (edge < cy < nx - edge and edge < cx < ny - edge):
        continue                                           # filter-edge artefacts
    rows, cols = np.nonzero(m)
    if (np.ptp(cols) + 1) > MAX_ASPECT * (np.ptp(rows) + 1):
        continue                                           # tip-change streak along the scan line
    sites.append([cy, cx])
    zpk.append(zmap[m][np.argmax(np.abs(zmap[m]))])
kept = []                                                  # strongest first; a weaker neighbour is absorbed
for i in np.argsort(-np.abs(zpk)):
    if all(np.hypot(sites[i][0] - sites[j][0], sites[i][1] - sites[j][1]) > MERGE_PX for j in kept):
        kept.append(i)
coords = np.array([sites[i] for i in kept])                # (row, col) of each site
zpk = np.array([zpk[i] for i in kept])
print(f'{len(coords)} defect sites from {ncomp} regions beyond {Z_THRESH:g} sigma')

# ---- (e) probability mask -----------------------------------------------------
intensity = np.minimum(np.abs(zpk), 3 * Z_THRESH) / (3 * Z_THRESH)    # saturating weight
radius = 25 * intensity
xg = np.arange(nx)
prob = 0
for (row, col), r, w in zip(coords, radius, intensity):
    prob += st.gauss2d(xg, xg, p=[col, row, r, r, w, w])
prob /= np.max(prob)


def draw_from_mask(num_points):
    """Rejection sampling: a random pixel is kept with probability prob[pixel]."""
    out = []
    while len(out) < num_points:
        x, y = np.random.randint(0, nx, size=2)
        if np.random.rand() < prob[x, y]:
            out.append([x, y])
    return np.array(out)


# ---- (f) the two parts of the sampling mask -----------------------------------
np.random.seed(SEED)
k = round(nx * ny * FRACTION)
uni = np.column_stack(np.unravel_index(np.random.choice(nx * ny, k, replace=False), (nx, ny)))   # (row, col)
ada = draw_from_mask(k)                                                                            # (row, col)

# ---- what each panel shows ----------------------------------------------------
px = L_NM / nx                                             # nm per pixel
REAL = (0, L_NM) * 2
dq = 2 * np.pi / (L_NM * 10)                               # 1/Angstrom per FT pixel
c0 = nx // 2
FOURIER = (-(c0 + 0.5) * dq, (nx - c0 - 0.5) * dq) * 2
nm = lambda p: (np.asarray(p, dtype=float) + 0.5) * px    # pixel index -> nm, at the pixel centre
full = lambda a: (float(np.min(a)), float(np.max(a)))     # limits of a plain imshow

topo_pm, band_pm = z * 1e12, z_masked * TO_PM
PANELS = {   # letter: (title, array, colormap, limits, extent)
    'a': ('Topography', topo_pm, MAP_CMAP, full(topo_pm), REAL),
    'b': ('FT', z_ft, stmpy.cm.gray_r, fs.shared_clim([z_ft], zero_floor=True, nsigma=3), FOURIER),
    'c': ('Band-pass filtered', band_pm, MAP_CMAP, full(band_pm), REAL),
    'd': ('Defect locations', band_pm, MAP_CMAP, full(band_pm), REAL),
    'e': ('Probability mask', prob, MAP_CMAP, (0.0, 1.0), REAL),
    'f': ('Combined mask', topo_pm, MAP_CMAP, full(topo_pm), REAL),
}
HEIGHTS = 'acdf'                                           # panels whose values are heights

# ---- layout, in inches --------------------------------------------------------
W = fs.WIDTHS['col']
MARGIN, GAP, TITLE = 0.03, 0.05, 0.16
BAR, BAR_GAP = 0.12, 0.03
STRIP = BAR + BAR_GAP if COLORBARS else 0.0                # room under each row for colorbars
S = (W - 2 * MARGIN - 2 * GAP) / 3                         # panel side
X = [MARGIN + col * (S + GAP) for col in range(3)]
Y = [MARGIN + 2 * STRIP + S + TITLE + 0.02, MARGIN + STRIP]    # row bottoms, top row first
H = Y[0] + S + TITLE
fig = fs.new_figure('col', H)
box = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])

ax, ims = {}, {}
for i, letter in enumerate('abcdef'):
    row, col = divmod(i, 3)
    title, data, cmap, lim, extent = PANELS[letter]
    ax[letter] = box(X[col], Y[row], S, S)
    ims[letter] = fs.image(ax[letter], data, extent=extent, cmap=cmap, vmin=lim[0], vmax=lim[1])
    ax[letter].set_title(title, fontsize=7, fontweight='bold', pad=3)
    fs.panel_label(ax[letter], letter, on_image=True)

# (b) the two scales of the band-pass filter: |q| at 2 sigma_q, with sigma_q = N / (2 pi sigma) FT pixels
for sigma, lw, ls in ((LP_SIGMA, 1.0, '-'), (BG_SIGMA, 0.7, '--')):
    ax['b'].add_patch(Circle((0, 0), 2 * nx / (2 * np.pi * sigma) * dq, fill=False, ec='r', lw=lw, ls=ls))

# (d) one cross per defect site
ax['d'].plot(nm(coords[:, 1]), nm(coords[:, 0]), 'rx', ms=3.5, mew=0.9)

# (f) the sampled pixels, adaptive drawn over uniform. Dot size and transparency are the
# old script's; the legend keeps its box so it can be read over the image.
ax['f'].scatter(nm(uni[:, 1]), nm(uni[:, 0]), s=0.18, c='C0', alpha=0.45, label='Uniform 5%')
ax['f'].scatter(nm(ada[:, 1]), nm(ada[:, 0]), s=0.18, c='r', alpha=0.45, label='Adaptive 5%')
ax['f'].legend(loc='upper right', markerscale=8, frameon=True, framealpha=0.85, borderpad=0.25,
               handlelength=0.8, handletextpad=0.2, labelspacing=0.15, borderaxespad=0.25)

for letter, a in ax.items():                               # marks must not move the image limits
    extent = PANELS[letter][4]
    a.set_xlim(extent[:2]); a.set_ylim(extent[2:])

fs.scalebar(ax['a'], 10, '10 nm', color='w', size=8.6)     # (c) to (f) share it
# No backing, so nothing of the transform is hidden. A Bragg peak sits just above this
# corner, so the bar is pushed 3 pt down and 5 pt right of the default corner: the peak
# is then over the "5", which is shorter than the "Å" and the superscript beside it.
fs.scalebar(ax['b'], 0.5, '0.5 Å$^{-1}$', color=fs.INK, size=8.6, anchor=(1.06, -0.035))

for letter, spec in COLORBARS.items():
    row, col = divmod('abcdef'.index(letter), 3)
    if spec == 'pm':
        assert letter in HEIGHTS, f'({letter}) is not a height, so it has no pm scale'
        lo, hi = ims[letter].get_clim()
        spec = (f'{lo:.0f}'.replace('-', '−'), f'{hi:.0f} pm'.replace('-', '−'))
    fs.colorbar(ims[letter], box(X[col], Y[row] - BAR_GAP - BAR, S, BAR), labels=spec,
                inset=True, horizontal=True)

fs.save(fig, 'fig7_adaptive_pipeline_cebi')
