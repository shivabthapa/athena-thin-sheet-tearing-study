# GitHub Pages deployment

Public repository: [shivabthapa/athena-thin-sheet-tearing-study](https://github.com/shivabthapa/athena-thin-sheet-tearing-study)

Live site: [https://shivabthapa.github.io/athena-thin-sheet-tearing-study/](https://shivabthapa.github.io/athena-thin-sheet-tearing-study/)

GitHub Pages is configured to deploy from branch `main`, path `/` (repository root), with HTTPS enforced. The site contains the curated dashboard, report, compact diagnostics, figures, and selected movies. Native ATHDF snapshots, restart files, checkpoints, and temporary QA files are excluded.

To update: refresh only the intended dashboard assets and run `python scripts/update_asset_manifest.py` followed by `python scripts/check_site.py`. Review staged files to ensure no native simulation data, credentials, or temporary QA output is included. Commit and push to `main`; GitHub Pages deploys the root contents automatically. Check the Pages API and public URL after the deployment completes.

The four homepage comparison figures can be regenerated from the already archived diagnostic CSVs with `python scripts/build_web_plots.py`; this only redraws the selected web plots and does not rerun the analysis. All published MP4s can be transcoded for web playback with `python scripts/repair_browser_videos.py --ffmpeg /path/to/ffmpeg` using a build with `libx264` support.

Q8, Q9, Q10, and Q11 production analyses are complete through `t=50` (201 native fields each for Q8/Q9/Q11). Q8 and Q11 have important resolution limits, and none of Q8/Q9/Q11 establishes a sustained Sweet–Parker layer or secondary plasmoid chain. Q7's saved native output ends at `t=47.50`; the continuation ended cleanly at its time limit without advancing beyond `t=47.50`; the finalizer remains waiting for `t=50`.

## Browser video check

All 22 published MP4 assets are H.264 High Profile, `yuv420p`, with `+faststart`; dimensions, frame rates, frame counts, and durations are recorded in `assets/data/BROWSER_VIDEO_AUDIT.csv`. Browser testing can be repeated with Playwright and Chromium using `PLAYWRIGHT_BROWSERS_PATH=qa/pw-browsers PYTHONPATH=qa/tools python scripts/test_browser_video_playback.py`. The test opens the public site, checks the eight visible players (load, play, nonzero seek, play after seek), and repeats playback and seek checks for every remaining published MP4. QA captures and browser binaries stay out of the public repository.
