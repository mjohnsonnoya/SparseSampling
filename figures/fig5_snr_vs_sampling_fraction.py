"""Fig. 5 (feature SNR of the reconstruction against sampling fraction, BSCCO),
built to the house standard. In the manuscript since 2026-11-28 as
paper/fig5_snr_vs_sampling_fraction.pdf (commit a554ea5 in paper/). Same plot as
the file it replaced, paper/snr_vs_sparsity.pdf, which a notebook cell saved
straight from matplotlib. Writes to figures/out/ only.

For each sampling fraction the full-grid map is subsampled with 3 random masks,
reconstructed by BPDN, and scored with the feature SNR that Fig. 4 illustrates.
The line is the mean over the 3 masks and the band is +-1 standard deviation
(numpy's default, the population form). The dotted line is the SNR of the
full-grid map itself.

All of that is computed in snr_bscco.py; the 24 numbers match the ones the
notebook printed, to the two decimals it printed. The first run takes about
3 min (15 min on one core); later runs read the stored sweep.

Differences from the notebook figure: built at 3.375 in (one column) in Arial
(the old file was 5.9 in wide, in DejaVu Sans, as Type 3 fonts), and the legend
has no box around it (the house style, figstyle.py). Nothing else.

Usage: .venv/bin/python figures/fig5_snr_vs_sampling_fraction.py
       -> figures/out/fig5_snr_vs_sampling_fraction.pdf
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import data_bscco
import snr_bscco as snr
import figstyle as fs

if __name__ == '__main__':                                # the sweep may start worker processes
    by_fraction, gt_snr = snr.load_sweep(data_bscco.load()['gt_fA'],
                                         processes=min(8, os.cpu_count() or 1))
    fractions = sorted(by_fraction)
    pct = np.array(fractions) * 100
    mean = np.array([np.mean(by_fraction[f]) for f in fractions])
    std = np.array([np.std(by_fraction[f]) for f in fractions])

    W, H = fs.WIDTHS['col'], 2.30
    fig = fs.new_figure('col', H)
    ax = fig.add_axes([0.40 / W, 0.32 / H, (W - 0.40 - 0.05) / W, (H - 0.32 - 0.20) / H])
    ax.plot(pct, mean, 'ko-', lw=1, ms=3.5)
    ax.fill_between(pct, mean - std, mean + std, alpha=0.25, color='k', lw=0.5, label='±1 std')
    ax.axhline(gt_snr, ls=':', color='r', lw=1, label='Ground truth')
    ax.set_xlabel('Sampling fraction (%)')
    ax.set_ylabel('SNR (signal / noise floor)')
    ax.set_title('Feature SNR')
    ax.legend(loc='lower right')

    fs.save(fig, 'fig5_snr_vs_sampling_fraction')
