# Digital lab notebook

## 2026-11-29

- Updated the analysis to work at the campaign level, preserving observed start and end years and defining period by the maximum recorded year.
- Documented that fatality estimates are averaged across annual records and category codes are combined by the campaign-level mode, with ties resolved to the lowest code.
- Added an explicit campaign-size bin (<10,000 vs. 10,000 or greater), while retaining comparisons across each of the six original size bands.
- Expanded the pairwise table to include both group means, their difference, standard error, two-sided p-value, and within-family Bonferroni p-value. Added italics for raw p < .05 and bold for adjusted p < .05 in exported tables.
- Produced and ran the script, generating the period charts, three category violin plots, one table image, an Excel table, and separate violin and CI charts for all 25 comparisons (56 PNGs total).
- Removed the prior output folder and saved the replacement files in `output_8827b99/`.
- Updated the notebook, original prompt text, and results summary. No source data was added to GitHub.
- Verification: the script ran successfully. The earlier-vs-later Welch test had p = 0.1835; none of the 25 pairwise comparisons remained significant after within-family Bonferroni adjustment.

## Actions before GitHub upload

- Confirmed that the notebook has four code sections and the script defines no new functions.
- Checked the output directory contains 56 PNG figures plus the Excel comparison table.
- Reviewed the source-data handling rule and excluded the workbook from repository updates.
