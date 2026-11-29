# Full summed-fatality analysis

This is the full prior NAVCO analysis rerun with summed annual `fatalities_high` per campaign, in addition to the duration-by-summed-fatalities analysis already in this directory. The existing duration analysis and its files remain intact.

- `Full_Summed_Analysis.ipynb` — four code sections with prompt excerpts, explanations, assumptions, and a gallery of the generated charts.
- `Full_Summed_Analysis.py` — matching modular script with no user-defined functions.
- `FULL_SUMMED_RESULTS.md` — test results and interpretation flags.
- `output/full_summed_analysis/` — 26 PNGs and the pairwise Excel table.
- `Duration_Analysis.ipynb` and `output/` — the separate duration analysis.

Run from the repository root with `python alternative_summing/Full_Summed_Analysis.py`. Place `NAVCO2-1_ForPublication.xlsx` in `data/` or upload it in Colab. Source data is not included.

The summed outcome assumes annual values are distinct and non-overlapping. Duration group codes are modal within campaign ID, ties choose the lowest code, and campaign end year is the maximum observed year. See the results and notebook for detailed caveats.
