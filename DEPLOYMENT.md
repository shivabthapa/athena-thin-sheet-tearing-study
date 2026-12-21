# GitHub Pages deployment status

Checked 2026-12-21. The connected GitHub identity is `shivabthapa`. A fresh repository search for `shivabthapa/athena-thin-sheet-tearing-study` returned no repository. This session's GitHub integration exposes read/edit/commit operations for repositories that already exist, but has no repository-creation or GitHub Pages settings operation. On the Discovery host, `gh` is absent, no Git credential helper is configured, no SSH agent is present, and GitHub token/askpass environment variables are unset. Therefore the new repository cannot be created or pushed from the available authenticated paths. No deployment is claimed and the target live URL is not verified.

The local site source is complete and self-contained under `research_dashboard/`. It excludes Athena++ raw snapshots, restart files, and temporary frame caches. Q10 production and its analysis are complete through `t=50`; its movie, reduced diagnostics, and comparison figures are included locally. Q8, Q9, and Q11 remain validation-only. Q7 did not reach its `t=50` target: native output ends at `t=47.50`, and finalizer job 11417331 remains active.

## Publish from an authenticated host

1. Create a public repository named `athena-thin-sheet-tearing-study` under `shivabthapa`.
2. Copy this directory's site contents to the repository root, excluding `qa/` working captures, raw simulation data, and checkpoints.
3. Push the default branch (`main`).
4. In repository Settings → Pages, select **Deploy from a branch**, branch `main`, folder `/ (root)`; alternatively configure a GitHub Actions Pages workflow.
5. Wait for the Pages deployment to finish and verify `https://shivabthapa.github.io/athena-thin-sheet-tearing-study/`.
6. Check the report PDF, CSV links, movie playback, figures, navigation, MathJax, and mobile layout. Refresh run statuses from current Slurm/native output before publishing if the site was copied later.
