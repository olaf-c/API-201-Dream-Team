# Digital lab notebook

Dates below use America/New_York and follow the dated activity in the chat log. Entries appear only for days with project or repository changes.

## 2026-11-20
- Started the NAVCO fatality-analysis deliverables using the supplied workbook and codebook.
- Created the analysis notebook, matching modular Python script, and repository archive. Added data loading, cleaning, requested group comparisons, and initial charts; ran the analysis to produce outputs.

## 2026-11-21
- Revised the saved notebook and script in response to the analysis and visualization requests, then refreshed the repository archive.
- Reviewed the editorial chart direction and palette using the supplied visual references.

## 2026-11-22
- Before upload, organized the notebook into four code sections and added the relevant prompt excerpts, code explanations, and explicit assumptions. Kept the script modular and without user-defined functions.
- Pinned package versions and replaced numeric and text `-99` sentinels with missing values in a cleaned copy of the workbook; retained the original locally and excluded source data from GitHub.
- Implemented and ran the requested analyses: separate success-group regressions with 95% confidence bands; the pre/through-1994 versus post-1994 Welch test; campaign-level ANOVAs for flank response, violent-flank status, and campaign size; and pairwise Welch comparisons with Bonferroni adjustment.
- Generated the charts and pairwise-table image. Refined the editorial styling with colorblind-friendly group colors, right-side legends, quartile lines, white-circle means, and translucent jittered points. Confirmed the script completed and produced the figures.
- Prepared the notebook and eight PNG outputs for upload, checking that the workbook/source data was not included.
- Initialized the GitHub repository with its license and uploaded the NAVCO fatality-analysis notebook and eight generated PNG outputs. No source workbook or raw data was committed.

## 2026-11-25
- Added `AGENTS.md` with repository-specific AI rules, this digital lab notebook, and `RESULTS_SUMMARY.md`.
- Moved the eight PNGs from the repository root into `output_17246b2/`. This folder name identifies the repository revision that held the images before this organizational change.
- No analysis code or source data was changed.

## 2026-11-26
- Removed all ANOVA comparisons and the fitted linear regression over time from the analysis code and notebook. Kept annual means by success status and added 95% bootstrap confidence intervals on the line chart.
- Retained the pre/post-1994 two-sided Welch test and the campaign-level pairwise Welch comparisons with Bonferroni adjustments.
- Added a three-factor set of pairwise mean-difference line charts with 95% Welch confidence intervals; updated the pairwise table to include interval bounds.
- Ran the modular script successfully. It generated 11 figures/tables in the new `output_ba65064/` directory. No source data was uploaded.
- Updated repository guidance and results documentation to describe the current methods and output-folder convention.

## 2026-11-29
- Restored visibility of analysis outputs after finding the updated notebook had no saved figures and the new output folder contained only a placeholder.
- Uploaded all 11 generated PNG figures and the pairwise comparison table to `output_ba65064/`.
- Added a generated-figures gallery to the notebook so the annual estimate chart, group violins, pairwise confidence-interval charts, and table are visible when browsing the notebook.
- No analysis methods or source data were changed.
- Updated the requested analysis structure to four sections: upload/packages, cleaning, descriptive graphs, and pairwise comparisons. Reintroduced separate success-group regressions because the latest prompt requested them.
- Added year-period mean confidence intervals, pair-specific violin panels, and horizontal pairwise confidence-interval number lines; corrected the campaign-size interval axis to show thousands and avoid overlapping tick labels.
- Ran the modular script successfully. It generated 13 figures, including the pairwise comparison table image. No source data was added to the repository.
- Refreshed the original AI prompt text, notebook gallery, results summary, and modular Python script; added the figures to a new revision-named output folder.
- Followed the clarification that no regression or ANOVA analysis was requested: replaced the regression figure with descriptive annual means and bootstrap confidence intervals and removed regression language from the prompt, notebook, and results summary. No ANOVA was present in the active analysis.
- Regenerated the 13 figures and pairwise table in a fresh versioned output folder; retained the four requested notebook code sections and added assumptions for annual bootstrap intervals and pairwise Welch confidence intervals.
- Applied the later prompt revision: removed the annual success-group chart as well as regression code, leaving the specified pre/post-1994 and campaign-group descriptive figures. No ANOVA analysis is included.
- Regenerated 12 requested figures and table assets in the fresh `output_1c34ea8/` directory and refreshed the notebook gallery and original prompt text.
- Reworked the year analysis to aggregate fatalities by campaign ID and classify campaigns by their latest observed year; used campaign-level means in the Welch comparison.
- Added standard error of the difference to the pairwise table. Produced separate violin and two-group mean confidence-interval images for every one of the 24 subgroup pairs (48 pair-specific figures).
- Deleted all prior versioned output folders and replaced them with 54 images in `output_113acfc/`. Updated the notebook, prompt, and results summary. The active script contains no regression, ANOVA, or user-defined functions.

## 2026-11-29
- Switched the year comparison and group summaries to campaign-level aggregation: average annual `fatalities_high` within campaign ID, assign period by the latest observed year, and combine category codes by mode (ties go to the lowest code).
- Documented the proxy end-year rule, the loss of within-campaign category changes under modal aggregation, and the distinction between average annual estimates and campaign totals.
- Added the two-bin campaign-size contrast (<10,000 vs. 10,000 or greater) while retaining all six original size categories. Counts among the 349 campaigns with usable fatality estimates (35 of the 384 IDs lack any usable fatality estimate) are: 27, 114, 130, 47, 7, and 17 across the six size bands; 7 have missing size. The binned counts are 141 and 201.
- Expanded the pairwise table with both group means, mean difference, standard error, two-sided p-value, and within-family Bonferroni p-value. Added italic raw-p and bold adjusted-p formatting in the table image and Excel workbook.
- Generated and ran the modular script successfully. It saved 56 PNGs and the Excel table under `output_8827b99/`; no regression or ANOVA was run.
- Before uploading, checked that the notebook has four code sections, the script defines no user functions, the generated figures and workbook are present, and the source workbook is excluded.
- Replaced the prior output folder in GitHub with the new 56-figure set and table. Updated the notebook, original prompt, results summary, and this log.
- Corrected the year-violin subtitle to state that each point is one campaign average. The campaign-level data aggregation was already correct; the saved PNG had an outdated caption because the image was generated before that caption edit. Regenerated the affected charts and clarified the prompt wording.
- The period Welch test returned p = 0.1835. Three pairwise raw p-values were below .05, but none remained below .05 after Bonferroni adjustment.
- Narrowed campaign-size pairwise analysis to the requested two bins; the descriptive graph still shows all six size categories. The final table has 10 comparisons, with a simple α/m header, printed family sizes, and correction rationale in the text above the code block. Explained the separate-family correction (m=6/3/1) and the global-family alternative (m=10) in the notebook prose. Adjusted title spacing and table layout to avoid overlap. Replaced prior outputs with 26 PNGs and an Excel table in `output_257994b/`.
- Added Welch test statistics to both year-analysis chart subtitles and made the m values explicit in the adjusted-p header and printed family-by-family.
