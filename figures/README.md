# Figures

**The rule of this folder:** a script at the top level generates a figure the
manuscript uses. Shared tools sit beside them, work for figures not yet in the
paper is in `in_progress/`, superseded code is in `obsolete/`, and nothing
generated is kept next to code: it all goes to `out/`.

## Which code makes which figure

Figure numbers follow `paper/main.tex` as of 2026-11-28. Run every command from
the repository root.

| Fig. | PDF in `paper/` | Made by | Data | Command |
|---|---|---|---|---|
| 1 | `fig1_ss_overview.pdf` | `fig1_ss_overview.py` | `data_bscco.py` | `.venv/bin/python figures/fig1_ss_overview.py` |
| 2 | `fig2_drift_correction_standard.pdf` | `fig2_drift_correction_standard.py` | none (self-contained toy model) | `.venv/bin/python figures/fig2_drift_correction_standard.py` |
| 3 | `fig3_drift_results.pdf` | `fig3_drift_results.py` | `data_bscco.py` | `.venv/bin/python figures/fig3_drift_results.py` |
| 4 | `fig4_snr_illustration.pdf` | `fig4_snr_illustration.py` | `data_bscco.py`, `snr_bscco.py` | `.venv/bin/python figures/fig4_snr_illustration.py` |
| 5 | `fig5_snr_vs_sampling_fraction.pdf` | `fig5_snr_vs_sampling_fraction.py` | `data_bscco.py`, `snr_bscco.py` | `.venv/bin/python figures/fig5_snr_vs_sampling_fraction.py` |
| 6 | `fig6_adaptive_sampling_cebi.pdf` | `fig6_adaptive_sampling_cebi.py` | `data/2019-07-11-002 LIY local corr new.spy` | `.venv/bin/python figures/fig6_adaptive_sampling_cebi.py` |
| 7 | `fig7_adaptive_pipeline_cebi.pdf` | `fig7_adaptive_pipeline_cebi.py` | `data/CeBi_2019_raw/2019-07-15/2019-07-15_CeBi_00017.sxm` | `.venv/bin/python figures/fig7_adaptive_pipeline_cebi.py` |

Checked on 2026-11-16 by rendering both and comparing pixels:

- Figs. 1 and 2: the command above reproduces the PDF in `paper/` exactly.
- Fig. 3: in the paper since 2026-11-26 (commit `822d3a7` in `paper/`, scale
  bars moved in `09e9ef1`); the command above reproduces the current PDF. It
  is the J16 version: drift field from
  the co-acquired topography, 8 px cropped from each edge, Fourier panels shown
  out to the Bragg wavevector. Two values in the script still carry a TODO to
  confirm with Richard: the lattice constant and the crop width. The script's
  docstring says why the crop is 8 px on every side.
- Fig. 4: in the paper since 2026-11-26 (commit `17654b8` in `paper/`); the
  command above reproduces that PDF. It replaced `SNR_Illustration.pdf`, which
  came from the cell of
  `notebooks/Sparse_sampling_figure_plot_for_40_nm_map.ipynb` that saves
  `linecut_combined.pdf`; Illustrator then added only the "(a)" and "(b)"
  labels (`paper/linecut_combined.pdf` is the notebook's own output). The
  script draws the linecut the metric uses, which that cell did not quite do,
  and plots the profile in units of the noise floor. Its docstring lists every
  difference.
- Fig. 5: in the paper since 2026-11-28 (commit `a554ea5` in `paper/`); the
  command above reproduces that PDF. It replaced `snr_vs_sparsity.pdf`, which
  came from the same notebook: the cell beginning `sparsity_levels = [...]`
  (the sweep) and the next one (the plot). The script's 24 numbers equal the
  ones that cell printed. Only the size, the font and the legend box differ;
  the script's docstring says how.
- Fig. 6: in the paper since 2026-11-28 (commit `ab16477` in `paper/`); the
  command above reproduces that PDF. It replaced `figure3_ASS.pdf`, which came
  from the cell of `notebooks/Adaptive_sparse_sampling.ipynb` under the first
  "Compare the two results": six panel PDFs, assembled in Illustrator. That
  cell drew its sampling points with no seed, so the old panels cannot be
  regenerated; the script fixes a seed, so its points differ. The map keeps
  the old figure's colors (viridis, red dots). The gate warns about red on
  green; whether red stays is a question for Jenny (Q1 in
  `revision-tracker/jenny-2026-10-24-response.md`). The pixel size behind the
  scale bars carries a TODO to confirm with Richard. The script's docstring
  lists every difference.
- Fig. 7: in the paper since 2026-11-28 (commit `8ab613b` in `paper/`); the
  command above reproduces that PDF. It replaced
  `figure_ASS_pipeline_cebi_topo.pdf`, which `obsolete/fig_ASS_pipeline_cebi.py`
  made. The pipeline is that script's, line for line and with the same seed,
  so the defect sites, the mask and the sampled points are the old figure's
  (compared array by array). It has scale bars but no colorbars, on purpose:
  the figure shows a method, and nothing in the text rests on a value read
  from a panel. The gate warns about red on green, as for Fig. 6. The
  script's docstring lists every difference.
- The notebook cells behind the old Figs. 4, 5 and 6 save into
  `~/Desktop/fig1/`, outside this repository.

`data_bscco.py` is the one data step behind Figs. 1, 3, 4 and 5: instrument
files in, arrays out, about 2 s, nothing cached. Its docstring lists the input
files and what each returned array is.

`snr_bscco.py` holds the feature SNR: the linecut Fig. 4 draws and the sweep
Fig. 5 plots, so the picture and the numbers come from one definition. The sweep
is slow (24 reconstructions), so its result is stored in `out/cache/` and reused
until the settings or the data change.

## Layout

```
figures/
  README.md                          this file
  figstyle.py                        house style: Arial, final width, unsampled images, scale bars, colorbars
  check_figure.py                    the gate: audits a PDF against the Hoffman checklist
  data_bscco.py                      data behind Figs. 1, 3, 4 and 5
  snr_bscco.py                       the feature SNR behind Figs. 4 and 5
  fig1_ss_overview.py                Fig. 1
  fig2_drift_correction_standard.py  Fig. 2
  fig3_drift_results.py              Fig. 3
  fig4_snr_illustration.py           Fig. 4
  fig5_snr_vs_sampling_fraction.py   Fig. 5
  fig6_adaptive_sampling_cebi.py     Fig. 6
  fig7_adaptive_pipeline_cebi.py     Fig. 7
  in_progress/                       CeBi SNR work for a figure not yet in the paper (J27)
  obsolete/                          superseded scripts, with obsolete/README.md saying why
  out/                               everything generated (not in git); out/check/ holds the gate's renders,
                                     out/cache/ the stored SNR sweep
```

When a script stops generating a manuscript figure, move it to `obsolete/` and
add a line to `obsolete/README.md`. When a new one starts, add a row to the
table above.

## The loop for changing a figure

The figure rules are Sec. V and Appendix A of J. E. Hoffman, "How To Write a
Scientific Paper" (https://hoffman.physics.harvard.edu/Hoffman-Example-Paper.pdf,
copy in `references/`). Figures are code only: no Illustrator pass.

1. **Edit the script** for that figure (it imports `figstyle` as `fs`).
2. **Build.** Run the command from the table. Output lands in `figures/out/`.
   `fs.save` refuses a figure that is not 3.375 or 7.0 in wide or that has
   text under 6 pt.
3. **Gate.** `.venv/bin/python figures/check_figure.py figures/out/<name>.pdf`.
   No FAIL may remain; every WARN gets a decision.
4. **Look.** Open `figures/out/check/<name>.png` at 100% zoom (that is print
   size) and tick the "needs eyes" list the gate prints, against the caption.
5. **Promote.** Pull `paper/`, copy the PDF in, give the before/after report,
   commit and push after approval (see `CLAUDE.md`, "Manuscript workflow").

Audit everything the manuscript includes: `check_figure.py --paper`.

## Who enforces what

| Hoffman rule | By construction (`figstyle`) | Checked (`check_figure`) |
|---|---|---|
| Build at the final column width | `new_figure('col' or 'full')`; `save` refuses other widths | `width`, using the width `main.tex` includes the file at |
| Vector format; Arial throughout | rcParams: Arial text and math, TrueType embedding; import fails without Arial | `fonts`: Type 3, non-Arial or unembedded fonts fail |
| No font under 6 pt in the printed figure | `save` refuses | `font size`, at print scale |
| Honest pixels, no interpolation | `image()` embeds the data array itself | `pixels`: embedded raster sizes must equal the data shapes `save` records in the PDF keywords |
| Same-palette images share a colorbar | `shared_clim()` + `colorbar()` | eyes |
| Scale bar with its number on every image set | `scalebar()` in data units | eyes |
| No red-green combinations | | `red-green`: color pairs that merge under simulated deuteranopia |
| Data-ink, no chart-junk, horizontal words, axes with units, full legend | | eyes |
| Caption explains every mark, analysis step and error bar; STM setup, bias modulation, temperature, field; citations | | eyes; the gate prints the caption and notes whether setup and temperature appear |

## Two departures from the guide's Appendix A

- **`rasterized=True` is not used for data images.** The guide recommends it,
  but under matplotlib 3.10 it resamples the image to the output dpi, and with
  fewer than 3 output pixels per data pixel it smooths while doing so (measured:
  a 256-color image gains thousands of new colors). That is how the 250 px maps
  became blurred 308 px rasters. `fs.image` reaches the guide's stated goal by
  embedding the array unsampled (`interpolation='none'`, not rasterized).
  macOS Preview still smooths images on screen; Acrobat and Illustrator do not.
- **Sub/superscripts under 6 pt are a WARN, not a FAIL.** This is an
  interpretation, not Jenny's stated rule; the test is in `check_figure.py`
  (runs of one or two characters).

## Moving a notebook figure onto the standard

1. Put the data step in a function (as `data_bscco.py` does), so the figure does
   not depend on notebook cell order.
2. Build with `fs.new_figure('col' | 'full', height)`; draw images with
   `fs.image(ax, data, extent=...)` and limits from `fs.shared_clim`.
3. Save with `fs.save(fig, name)`, never `bbox_inches='tight'`.
4. Run the gate, look, then add the row to the table above.
