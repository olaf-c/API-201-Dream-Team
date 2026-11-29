# Summed fatalities by campaign duration

This is an additional analysis of summed annual `fatalities_high` estimates by campaign duration. It is separate from the repository's primary analysis and does not modify its files.

## Files

- `Duration_Analysis.ipynb` — four sections: upload/packages, cleaning and campaign aggregation, descriptive violin, and pairwise duration comparisons. Includes a figure gallery and results notes.
- `Duration_Analysis.py` — the modular script used to generate the analysis; it defines no new functions.
- `output/` — violin chart, pairwise comparison table image, CSV, and Excel workbook.

## Run from the repository root

1. Install the pinned packages from `requirements.txt` at the repository root.
2. Place `NAVCO2-1_ForPublication.xlsx` under `data/`, or run the notebook in Colab and upload the workbook when prompted.
3. Run `python alternative_summing/Duration_Analysis.py`.

Outputs are written to `alternative_summing/output/`. Source data is not included in this folder.

## Duration definition and caveats

Duration is `last observed year - first observed year + 1`; gaps between observed years count toward the span. Duration groups use bands of 1 year, 2–3, 4–8, and 9+ years, chosen around the sample's duration quartiles. Fatality totals sum available annual estimates within campaign ID. This assumes the annual estimates are distinct, non-overlapping amounts; if they are cumulative or overlap, sums can double-count.
