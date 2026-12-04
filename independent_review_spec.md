# Independent Review Specification: SDGT Removal Analysis

Purpose: let a reviewer who has not seen the analysis code rebuild the cohort, the interval-censored likelihood, and the test, and compare results with the reference values below. Build from this specification, not from the analysis scripts.

## 1. Inputs

- OFAC SDN archive text files, 2001–2023 (sdnew01–07, sdnew08, sdnew09–15, sdnnew16–23). Each is a sequence of dated blocks.
- Date format in the archive: MM/DD/YY, at the start of each block (after a colon).
- Companion file: review_dataset.csv (1,457 rows, the cohort as analysed). Use it to check Section 4 and 5 without parsing the archive.

## 2. Parsing (to reproduce cohort counts)

2.1 Block split. A block begins at a line starting with a date in the form MM/DD/YY followed by a colon.
2.2 Relevance. A block is used only if the text of its first 1,500 characters contains the string SDGT.
2.3 Action. Classify a block as removal if its first 300 characters (whitespace collapsed) contain "removed", "deleted", or "deletions". Classify as addition if they contain "added". Otherwise skip.
2.4 Entry boundary. Within a block, flatten whitespace. An individual entry ends with a tag matching `(individual) [...SDGT...]` (optionally followed by a period). Each entry's text is the text between the previous such tag and this tag.
2.5 Primary name. Take the text after the last occurrence of "SDN list:" (case-insensitive) in the entry text, then the part before the first "(". Accept only if it begins with an uppercase surname followed by a comma. Surname = text before the first comma, uppercased.
2.6 Date of birth. Find "DOB" followed by text up to ";", ")" or ",". If it reads "D Mon YYYY" (one or two digit day), normalize to DDMONYYYY with two-digit day and uppercase month. Otherwise remove spaces and keep the text. Empty if absent.

Expected counts: 211 removal entries; 1,922 distinct (surname, DOB) keys for additions, of which 1,781 have a DOB and 141 do not.

## 3. Cohort (to reproduce 1,457)

3.1 Each addition key's designation date = its earliest addition date.
3.2 Merge keys into one individual when they have the same DOB (both non-empty) and surname similarity at least 0.80 (difflib SequenceMatcher ratio on surnames). Use union-find (transitive closure). Keys without DOB are not merged.
3.3 Designation date of an individual = minimum designation date within the group.
3.4 Event: the earliest removal date, among the group's keys, that is strictly after the designation date. If none, censored.
3.5 Censoring date: 2023-12-31 for all.

Expected: 1,457 individuals; 92 events; 29 distinct removal action dates among events.

## 4. Inspection grid

G = the set of all distinct SDGT block dates in the archive (both additions and removals, all years 2001–2023) plus 2023-12-31. Expected |G| = 341 (340 archive dates plus the end date).

## 5. Interval-censored likelihood

Let t be measured in days from the individual's designation date. For each individual:
- Let C = censoring time (days from designation to 2023-12-31).
- If event: R = first grid date ≥ removal date, minus designation date. L = latest grid date strictly before the removal date and after the designation date, minus designation date; if none, L = 0.
- If censored: contribute S(C).

Survival functions (λ > 0 rate per day):
- Closure (a): S(t) = exp(−λt).
- Closure (c): S(t) = (1 + θλt)^(−1/θ), θ > 0.

Log-likelihood: sum over events of log(S(L) − S(R)) plus sum over censored of log S(C).

## 6. Test

- H0 (closure a): maximise over λ with θ fixed at 0.001 (effectively exponential).
- H1 (closure c): maximise over (λ, θ). Use at least three starting values for θ (0.05, 0.5, 3.0) and λ at the H0 estimate. Nelder–Mead on log λ and log θ.
- LRT = 2 × (negative log-likelihood under H0 minus under H1), floored at 0.
- Threshold: 95th percentile of the LRT under the null, obtained by simulation (see Section 7).

## 7. Simulation (for threshold and power)

- Null: each individual's frailty z = 1 (closure a). Simulate T ~ Exponential(rate = λ0), where λ0 is chosen so that the expected number of events under the real censoring times equals 92. Event if T ≤ C. Removal date = designation date + T, and then L and R follow Section 5.
- Power: frailty z ~ Gamma(shape = 1/θ, scale = θ), mean 1, variance θ; with the same λ0 as above.
- Use seed 20261203 as the base seed. Report each replicate count.

## 8. Reference values (to check against)

| Check | Reference | Tolerance |
|---|---|---|
| Individuals | 1,457 | exact |
| Events | 92 | exact |
| Removal actions among events | 29 | exact |
| Grid size | 341 | exact |
| Closure (a) MLE λ (per day) | 1.3927e-05 | 0.1% |
| Closure (c) MLE λ (per day) | 1.4294e-05 | 0.1% |
| Closure (c) MLE θ | 0.6659 | 1% |
| Negative log-likelihood, closure (a) | 880.168 | 0.01 |
| Negative log-likelihood, closure (c) | 880.148 | 0.01 |
| Observed LRT on the real data | 0.040 | 0.01 |
| Null 95th percentile on the full grid (B = 700, base seed 20261223) | 2.91 | 0.3 (simulation noise) |
| Power at θ = 4 (1,000 datasets) | 0.171 | 0.03 |

Note on the observed LRT: it is 0.04 against a threshold near 2.9. Under the protocol, a non-rejection with power below 80% gives no verdict.

## 9. What a review should report

- Each count in Section 8, and whether it matches.
- Whether the closure (c) MLE and likelihood reproduce from review_dataset.csv alone (Section 5 and 6), without the parsing step. This is the most direct test of the likelihood code.
- Whether the parsing step reproduces the cohort counts (Section 2 and 3). This is the test of the archive handling.
- Any discrepancy, with the first line of code or spec where the two versions diverge.

Reviewer: ____________   Date: ____________
