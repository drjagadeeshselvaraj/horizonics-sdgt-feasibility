# Protocol Amendment v2.1 (dated 2026-12-03, before any hazard fit)

Applies to: Horizonics_SDGT_registered_report_v2 (Sections 5.2, 5.4, 6).

## Reason

A power simulation (preliminary, approximate design: 1,457 individuals, about 137 removal events, uniform censoring) found that the asymptotic 50:50 chi-squared mixture critical value gave a size of about 8.5% at nominal 5%. The asymptotic threshold is unreliable for this sample. The amendment replaces it with a parametric bootstrap under the fitted null.

## Changes

1. Likelihood-ratio threshold (Section 5.2). The critical value for the H2-versus-H1 test is the 95th percentile of the bootstrap null distribution. The bootstrap null is generated from closure (a) fitted to the observed data (exponential with the fitted rate), with the same sample size and censoring pattern as the observed data. It uses B = 999 replicates, each refit under both closures. The asymptotic mixture is reported as a secondary comparison only.

2. Power target (Section 5.4). Power is assessed for a frailty variance θ = 0.5 (gamma, mean 1), a moderate heterogeneity, pre-specified here. The verdict thresholds are unchanged: at least 1,000 individuals, at least 100 removal events, and simulated power at least 80% at θ = 0.5. If simulated power is below 80%, the result is reported as underpowered regardless of the observed p-value.

3. Size check. The power simulation must also report the empirical size of the bootstrap test under the null. A size outside 3% to 7% is reported as a failure of the test calibration, and the verdict is withheld.

4. Seed. Bootstrap and simulation seeds are the protocol seed 20261203, fixed before any run.

## What this amendment does not change

- The primary matching rule (v1.0 key) and the sensitivity rule (v1.1).
- The hypotheses, the closures tested, and the decision rules in Section 6, other than the test threshold.
- The 1,000-individual and 100-event thresholds.

## Disclosure

The power simulation that motivated this amendment was run on the observed event count, which was known before the amendment. The amendment is recorded before any hazard fit is run.
