# Horizonics: SDGT removal feasibility study

Code, data and checks for the feasibility study *Can Sanctions Removal Data Test Horizonic Closures? A Feasibility Study with Post Hoc Power Analysis of Exit Hazards under U.S. Terrorism Sanctions* (Selvaraj, Jagadeesh; ORCID 0009-0007-2314-4057). The article PDF is in this repository (`Horizonics_SDGT_feasibility_study_elsevier_v6_0.pdf`).

## What is here

| Folder | Contents |
|---|---|
| `code/` | Analysis scripts. `README.md` in that folder marks current and superseded scripts. `batched.py` is superseded and kept out of this folder. |
| `data/` | Cohort (`design_dedup.json`), inspection grid (`grid_all.json`), parsed records (`recs.json`), null distributions (`full_null.npy`, `null_B4999.npy`), calibration pools and sample. |
| `review/` | `review_dataset.csv` (1,457 individuals, 92 events, interval endpoints) and `independent_review_spec.md` (method and reference values for an independent check). |
| `calibration/` | Blind labelling sheet, labelled pairs, and the 34 excluded cases. |
| `matching/` | Matching rules v1.0 and v1.1, and protocol amendment v2.1. |
| `tables/`, `figures/` | Tables 1–4 as CSV, and Figures 1–3 as PNG with the data behind each. |

## Not included

The OFAC archive text files (2001–2023) are public and are not copied here. Download them from the OFAC archive of changes to the SDN list:
https://ofac.treasury.gov/specially-designated-nationals-list-sdn-list/archive-of-changes-to-the-sdn-list

Place the text files in the repository root as `sdnew01.txt` … `sdnnew23.txt` and `sdnew08.txt` (the names used in the archive). The scripts read them with the pattern `n_sdn*.txt`, so copy them with the `n_` prefix, or edit the glob in `code/parse.py`.

## Reproducing the reference values

Install dependencies: `pip install -r requirements.txt`.

Two routes, from the least to the most work:

1. **Likelihood only (no archive needed).** Use `review/review_dataset.csv` and `review/independent_review_spec.md`, sections 5 and 6. Reference values: closure (a) rate 1.3927e-05 per day; closure (c) rate 1.4294e-05 per day, θ = 0.666; negative log-likelihoods 880.168 and 880.148; observed LRT 0.040.
2. **Full pipeline (needs the archive).** Run `code/entries.py` (which uses `code/parse.py`), then `code/interval.py`. Check the cohort against `independent_review_spec.md` sections 2 and 3: 211 removal entries, 1,922 addition keys (1,781 with date of birth, 141 without), 1,457 individuals after merging, 92 events, 29 removal actions, 341 grid dates.

Power and size are simulation results. `code/interval.py` and `code/recheck.py` reproduce them with seed 20261203 and its derived seeds. Reference values and tolerances are in `independent_review_spec.md`, section 8. Current figures: power 6.2% at θ = 0.5, 11.0% at θ = 2, 16.0% at θ = 4 (interval-censored design); cross-check 17.1% at θ = 4 (independent-events design, 1,000 datasets).

## Status

- An independent reproduction has not yet been run. Please report any mismatch against `independent_review_spec.md`, section 8, as an issue.
- Licence: to be chosen by the author.

## Integrity

File checksums are in `SHA256SUMS` (SHA-256). Verify after download with `sha256sum -c SHA256SUMS`.
