# Campaign Average Fatality Analysis: 1995 and Later

This standalone analysis repeats the campaign-level descriptive and pairwise work using **average** `fatalities_high`, and includes the duration analysis in the same notebook. It keeps only campaigns whose latest observed year is after 1994.

## Files

- `Only_1995_And_Greater_Analysis.ipynb` — four analysis code sections, explanations and assumptions, with the generated figures displayed in the notebook.
- `Only_1995_And_Greater_Analysis.py` — equivalent modular script with no user-defined functions.
- `RESULTS.md` — summary of the filtered analysis and key interpretation flags.
- `output/` — figures and Excel pairwise comparison table.

## Run

From the repository root, put `NAVCO2-1_ForPublication.xlsx` in `data/` and run:

```bash
python only_1995_and_greater_analysis/Only_1995_And_Greater_Analysis.py
```

The workbook is source data and is not included in this folder. The analysis uses the repository's pinned packages: pandas 2.2.3, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8, seaborn 0.13.2, openpyxl 3.1.5, and ipython 9.18.1.

## Definitions

Each campaign ID contributes one arithmetic mean of its available campaign-year `fatalities_high` values. A campaign is retained when its latest observed year is 1995 or later; campaigns that began before 1995 remain eligible if they end later. Campaign end year is the maximum observed year, and duration is the inclusive span between the minimum and maximum observed years, including gaps.
