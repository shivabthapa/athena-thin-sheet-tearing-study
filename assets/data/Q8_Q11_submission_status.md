# Q7–Q11 live status and validation evidence

Status checked 2026-12-21 from Slurm accounting and native Athena++ output.

| Run | Validation job | Production job | Current status | Native coverage | Notes |
|---|---:|---:|---|---|---|
| Q7 | — | 11445287 | Slurm COMPLETED, exit 0 after reaching wall-time limit | `t=0–47.50`, 476 fields; target `t=50` not reached | Finalizer 11417331 is still RUNNING. Detailed modal/topology analysis remains frozen at `t=28.8`. |
| Q8 | 11446273 | Not submitted | Validation COMPLETED, exit 0 | 2 fields, `t=0–0.05` | Held because nominal SP half-width is 5.12 cells; changes both eta and seed. |
| Q9 | 11446274 | Not submitted | Validation COMPLETED, exit 0 | 2 fields, `t=0–0.05` | Production not submitted. No physical evolution result. |
| Q10 | 11446275 | 11446368 | Validation and production COMPLETED, exit 0 | 201 fields and HST through `t=50` | Q6-matched native-field analysis completed; see `Q6_Q10_timeseries.csv`, `Q6_Q10_topology.csv`, and `Q10_noise_budget.csv`. |
| Q11 | 11446276 | Not submitted | Validation COMPLETED, exit 0 | 2 fields, `t=0–0.05` | Held because the initial half-thickness is 5.12 cells on the specified mesh. |

## Validation values

Q8: `512×2048`, uniform `eta=1e-4`; finite fields; `rho_min=0.9644556`; `p_min=0.0486268`; sampled peak seed fraction `0.0499293`; maximum saved `|div B|=4.510836e-13`.

Q9: `512×4096`, uniform `eta=0.001`; finite fields; `rho_min=0.9342686`; `p_min=0.0483918`; sampled peak seed fraction `0.0998587`; maximum saved `|div B|=4.575819e-13`.

Q10 validation: `512×2048`, uniform `eta=0.001`; finite fields; `rho_min=0.9342182`; `p_min=0.0483902`; sampled peak seed fraction `0.0998586`; maximum saved `|div B|=7.838357e-13`. Production has 16 rank-local noise logs (18,912 aggregate records). Their second moments are 0.333344 and 0.333340. Cumulative logged total-energy increment is `4.5615e-8`; the Ito quadratic term is `2.7793e-8`; both are below `5e-9` of the initial total energy. The logged total also includes the `v·delta-p` work term.

Q11: `512×2048`, uniform `eta=0.001`; finite fields; `rho_min=0.9692878`; `p_min=0.0476512`; sampled peak seed fraction `0.0991719`; maximum saved `|div B|=4.387640e-13`.

## Q10 comparison with Q6

Both runs broaden to nearly the same endpoint: the magnetic-slope width proxy is `0.3668566` (Q10) versus `0.3666205` (Q6), current HWHM is `0.3203125` in both, and peak `|Jz|` is `5.55685` versus `5.42445`. One primary-scale closed-flux structure is first identified near `t=33.5`; the topology classifier can find two O candidates inside the same X-point pair, so that count is not evidence of two independent islands. The seeded mode histories are nearly coincident and do not show a sustained clean exponential interval. No secondary plasmoid chain is established.
