"""The QPI feature SNR of Figs. 4 and 5 (BSCCO, 40 nm, 250 x 250 px, -22 mV).

Fig. 4 draws the definition and Fig. 5 reports the result, so both import the
linecut and the metric from here: the picture cannot drift from the number.

It is a transcript of notebooks/Sparse_sampling_figure_plot_for_40_nm_map.ipynb
(the cell that defines reconstruct_from_indices and ft_linecut_snr, and the
sweep cell that begins `sparsity_levels = [...]`), with the notebook's names
and constants kept.

The metric, for a Fourier-transform magnitude `ft` (stmpy.tools.fft, zeroDC):
  1. take a linecut through the centre of the image at ANGLE_DEG, 300 px long
     and averaged over WIDTH px across (stmpy.tools.linecut);
  2. SNR = mean of the cut over SIGNAL  /  mean of the cut over NOISE.
SIGNAL (samples 60 to 89) sits on the QPI feature; NOISE (samples 0 to 29) is
the far end of the cut, where there is no feature.

The cut is centred on pixel coordinate (124.5, 124.5). The zero-frequency pixel
of a 250 px transform is index 125, so the cut passes about 0.7 px from the
Fourier origin. That is how the published numbers were computed; it is kept.

The sweep is 24 reconstructions of 20 to 60 s each, so its result is kept in
figures/out/cache/snr_bscco_sweep.json (generated, not in git) and reused while
the settings and the data are unchanged. Every mask is seeded, so recomputing
gives the same numbers.

Usage as a script (runs the sweep on up to 8 cores, about 3 min, and stores it):
    .venv/bin/python figures/snr_bscco.py
"""
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import stmpy.tools as st
from spgl1 import spg_bpdn

from data_bscco import PartialFourier

ANGLE_DEG = 51.5
WIDTH = 3                       # px averaged across the cut
NOISE = slice(None, 30)         # samples along the cut
SIGNAL = slice(60, 90)
FRACTIONS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
N_TRIALS = 3


def linecut_ends(shape):
    """End points (x, y), in pixel coordinates, of the SNR linecut. The cut
    runs from p0 (sample 0, the NOISE end) through the centre to p1."""
    H, W = shape
    L = W // 2 * 1.2
    center = (np.array([W, H]) - 1) / 2
    angle = ANGLE_DEG / 180 * np.pi
    step = np.array([L * np.cos(angle), L * np.sin(angle) * H / W])
    return center + step, center - step


def linecut(ft):
    """r (px along the cut) and the averaged intensity profile."""
    p0, p1 = linecut_ends(ft.shape)
    return st.linecut(ft, p0=p0, p1=p1, width=WIDTH)


def feature_snr(ft, signal=SIGNAL):
    """mean(signal window) / mean(noise window) along the linecut."""
    _, cut = linecut(ft)
    return np.mean(cut[signal]) / np.mean(cut[NOISE])


def reconstruct_from_indices(gt, idx):
    """BPDN reconstruction of the map `gt` from its pixels at flat indices idx
    (a simulated sparse scan: the samples are read off the full-grid map)."""
    k = len(idx)
    b_sim = gt.ravel()[idx]
    b_zeroDC = b_sim - np.mean(b_sim)
    sigma = 1e-2 * np.linalg.norm(b_zeroDC) / np.sqrt(k)
    x, *_ = spg_bpdn(PartialFourier(idx, gt.size), b_zeroDC, sigma, iter_lim=1e5, verbosity=0)
    return np.real(np.fft.ifft(x).reshape(gt.shape)) + np.mean(b_sim)


def _trial(job):
    """One point of the sweep: draw the mask, reconstruct, take the SNR."""
    gt, f, trial = job
    k = int(round(f * gt.size))
    rng = np.random.default_rng(seed=100 * int(f * 100) + trial)
    idx = np.sort(rng.choice(gt.size, size=k, replace=False))
    return feature_snr(st.fft(reconstruct_from_indices(gt, idx), zeroDC=True))


def sweep(gt, fractions=FRACTIONS, n_trials=N_TRIALS, processes=1):
    """Feature SNR of the reconstruction against sampling fraction.

    For each fraction, n_trials random masks are drawn (seeded by the fraction
    and the trial number, so the result is the same on every run), the map is
    reconstructed from those pixels, and the SNR of its transform is taken.
    Returns {fraction: [snr of each trial]}. processes > 1 runs the trials in
    parallel; only use it from a script guarded by `if __name__ == '__main__'`.
    """
    jobs = [(gt, f, t) for f in fractions for t in range(n_trials)]
    if processes > 1:
        with ProcessPoolExecutor(processes) as pool:
            snrs = list(pool.map(_trial, jobs))
    else:
        snrs = [_trial(job) for job in jobs]
    return {f: snrs[i * n_trials:(i + 1) * n_trials] for i, f in enumerate(fractions)}


CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'cache', 'snr_bscco_sweep.json')


def load_sweep(gt, processes=1):
    """The sweep and the ground truth's own SNR: (snr_by_fraction, snr_ground_truth).
    Read from CACHE when it was made with these settings and this map; otherwise
    computed (about 15 min on one core) and stored."""
    key = dict(fractions=FRACTIONS, n_trials=N_TRIALS, angle_deg=ANGLE_DEG, width=WIDTH,
               noise=[NOISE.start, NOISE.stop], signal=[SIGNAL.start, SIGNAL.stop],
               data=hashlib.sha1(np.ascontiguousarray(gt).tobytes()).hexdigest()[:12])
    if os.path.exists(CACHE):
        stored = json.load(open(CACHE))
        if stored['key'] == key:
            return {float(f): v for f, v in stored['snr'].items()}, stored['ground_truth']
    print(f'computing the SNR sweep ({len(FRACTIONS) * N_TRIALS} reconstructions) ...', flush=True)
    snr = sweep(gt, processes=processes)
    gt_snr = float(feature_snr(st.fft(gt, zeroDC=True)))
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, 'w') as fh:
        json.dump(dict(key=key, ground_truth=gt_snr,
                       snr={str(f): [float(v) for v in vals] for f, vals in snr.items()}), fh, indent=1)
    return snr, gt_snr


if __name__ == '__main__':
    import data_bscco
    snr, gt_snr = load_sweep(data_bscco.load()['gt_fA'], processes=min(8, os.cpu_count() or 1))
    print(f'ground truth: SNR = {gt_snr:.2f}')
    for f, vals in snr.items():
        print(f'{f:4.0%}: ' + ', '.join(f'{v:.2f}' for v in vals)
              + f'   mean {np.mean(vals):.2f}, std {np.std(vals):.2f}')
