# Matching Rule v1 (Protocol Amendment, Sensitivity Analysis)

Status: DRAFT for review. Not yet run. Thresholds are fixed by this file once the file is dated and the calibration sample is drawn.
Date written: 2026-12-03
Version: 1.0
Applies to: SDGT individual designations and removals, OFAC text archive 2001–2023.

## Purpose

The original matching rule (exact surname plus parsed date of birth) missed removals because of date formatting and alias variants. This rule is a documented revision, run as a sensitivity analysis. The original matching remains the primary analysis.

## Definitions

- Removal record: an individual entry in a removal block tagged SDGT.
- Designation record: an individual entry in an addition block tagged SDGT.
- Primary name: the name before the first parenthesis.
- Aliases: names listed inside the parenthesis, after "a.k.a.".
- Normalized date of birth (DOB): "DDMONYYYY" with two-digit day. Year-only DOBs are kept as "YYYY".
- Normalized place of birth (POB): the text after "POB" up to ";" or "(", lowercased, first comma-separated element.
- Name similarity: difflib SequenceMatcher ratio on normalized primary names (uppercase, apostrophes and hyphens removed).

## Rules, applied in order

1. Exact match. Surname and full normalized DOB both match. Accept. (Same as original rule.)
2. Alias match. A name in the removal record's alias list matches the primary name or an alias of a designation record (name similarity at least 0.90), AND the DOB matches or the POB matches. Accept.
3. Missing DOB. One or both records lack a parsed full DOB. Match when the normalized POB matches AND name similarity of primary names is at least 0.85. Accept only if neither record gives a conflicting DOB.
4. Year-only DOB. Match on DOB year alone is never sufficient. Require POB agreement in addition to a name similarity of at least 0.85.
5. Conflict rule. Reject any match where both records give a POB and the POBs disagree, regardless of the other rules.
6. Duplicate removal. A removal record whose primary name is an alias of another removal record in the same block is counted once.
7. Entity exclusion. Organizations parsed as individuals are excluded before counting. Detect by absence of a parsed DOB together with organization keywords (FOUNDATION, COMPANY, LLC, LTD, BANK, TRADING).

## Thresholds (fixed)

- Name similarity for rule 2: 0.90
- Name similarity for rules 3 and 4: 0.85

## Calibration (must be completed before the full run)

- Draw 20 pairs that rules 2–4 would ADD (not exact matches).
- Draw 10 pairs that the rules REJECT, from candidates whose primary-name similarity is at least 0.70 (v1.1).
- Exclude the 34 cases already reviewed by hand.
- Save the drawn pairs to a file with a random seed fixed in this document before labeling.
- Label each pair as SAME or DIFFERENT person using designation text only, before seeing the rule's output for that pair.
- Acceptance bar: at least 18 of 20 added pairs labeled SAME (90%).
- If the bar is not met, report it. Do not adjust thresholds on the same sample.

Random seed for calibration draw: 20261203

## Reporting

- Report original matching and revised matching side by side: matched persons, matched removal records, unmatched records.
- Report the calibration result, including the number of added pairs labeled SAME and DIFFERENT.
- Report the false-match estimate from calibration with a 95% interval.
- Primary analysis remains the original matching. The revised matching is a sensitivity analysis unless the protocol is amended before the hazard fit.

## Known limitations

- Transliteration variants can score below 0.85 even when they refer to the same person. Missed matches are expected and will be reported.
- Rules depend on parsed DOB and POB. Records where these fields are not parsed remain unmatched.
- The archive text is parsed without a stable identifier. Name-based matching cannot be fully verified.

## Change log

- v1.0 (2026-12-03): initial version, written after review of the 34 cases.
- v1.1 (2026-12-03, before any labeling): two amendments.
  (a) Rejection calibration candidate pool: name similarity threshold lowered from 0.85 to 0.70, so that pairs the rules reject can be drawn. The acceptance thresholds (0.90 for rule 2, 0.85 for rules 3 and 4) are unchanged.
  (b) Correction: the alias rule (rule 2) was implemented with a primary-name similarity gate of 0.85 in the calibration code. The rule as written does not contain that gate. The gate is removed for rule 2 so the code matches this file. Rules 3 and 4 keep the 0.85 gate, as written.
  Reason: the v1.0 candidate pool produced no rejected pairs, so rule rejections could not be calibrated. Both amendments were made before any pair was labeled.
