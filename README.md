# Thin-sheet tearing and reconnection dashboard

Static, responsive research site synthesizing the verified Q1–Q7 study and the Q8–Q11 follow-up status. Its primary clips show native `Jz` with reconstructed `Az` contours beside Athena++ outflow velocity `Vy`; Q6 and Q10 use stacked equal-aspect panels to preserve their full 4:1 outflow-to-inflow domain ratio. No raw snapshots or restart files are included in the site.

The Q10 production run (job 11446368) completed through `t=50` with 201 fields. Its native diagnostics show near-identical global broadening and seeded-mode evolution to Q6: final magnetic-width proxies 0.36686 versus 0.36662; current HWHM 0.3203125 for both; peak `|Jz|` 5.55685 versus 5.42445. Both exhibit one late primary-scale closed-flux structure, not a verified secondary plasmoid chain. Q8, Q9 and Q11 have only short validation runs; Q8/Q11 production was held for grid resolution, and Q9 production was not submitted.

Q7 job 11445287 exited Slurm `COMPLETED/0:0` after the wall-time limit at native `t=47.50` (476 fields), short of its `t=50` target. Its analysis finalizer 11417331 remains active; detailed mode/topology diagnostics are frozen at `t=28.8`. Q3 is documented only through its valid interval and excluded from physical conclusions.

## Files and reproducibility

The manifest is `data/runs.json`; compact run data are in `assets/data/`. The report source/PDF is in `report/` and `assets/reports/`. Q10 products include its full field-derived time series, topology samples, noise budget, comparison plots, and a 201-frame movie through `t=50`.

The clean movies can be rendered from native ATHDF data using `python research_dashboard/scripts/render_clean_comparisons.py Q1 Q2 ... Q7 Q10` in the project environment. The renderer reuses the audited field reader and `Az` reconstruction from `scripts/render_notebook_8panel.py`. Q6/Q10 stacked panels retain the full-domain physical aspect. After rendering, update the manifest and asset checksums, then run `python research_dashboard/scripts/check_site.py` and the FFmpeg checks documented in the report.

The public GitHub Pages site is available at <https://shivabthapa.github.io/athena-thin-sheet-tearing-study/>. Deployment configuration and update steps are documented in `DEPLOYMENT.md`.
