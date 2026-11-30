# %% [markdown]
# ## 1. Data upload and package installation
#
# **Requested prompt:** “Data upload” and “specify package versions.”
#
# **Code explanation:** Imports the pinned packages, reports their versions, and loads the NAVCO workbook. In Colab, the cell offers file upload; locally, it reads the workbook from data/.
#
# **Assumptions:** The workbook includes year, id, fatalities_high, success, flank_response, violent_flank, and camp_size. The upload contains one workbook. Pinned versions are pandas 2.2.3, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8, seaborn 0.13.2, openpyxl 3.1.5, and ipython 9.18.1, matching the repository requirements file. Figures are saved in this folder and displayed as the code runs.
#
# %%
# To install the versions listed in requirements.txt, uncomment and run:
# %pip install -r requirements.txt

import pathlib
import importlib.metadata
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import seaborn as sns
from scipy import stats
from IPython.display import display

INK = "#3A3532"
MUTED = "#746A64"
PAPER = "#FAF7F3"
GRID = "#E7DCD5"
BLUE = "#4C6572"
RUST = "#B24C2F"
PALETTE = [BLUE, RUST, "#E69F00", "#009E73", "#CC79A7", "#56B4E9"]

sns.set_theme(style="whitegrid", rc={
    "font.family": "serif", "font.serif": ["DejaVu Serif", "Georgia", "serif"],
    "figure.facecolor": PAPER, "axes.facecolor": PAPER,
    "axes.edgecolor": GRID, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 14,
    "axes.labelsize": 10, "font.size": 9,
})

REPO_ROOT = pathlib.Path.cwd()
if not (REPO_ROOT / "requirements.txt").exists():
    REPO_ROOT = REPO_ROOT.parent
DATA_PATH = REPO_ROOT / "data/NAVCO2-1_ForPublication.xlsx"
OUTPUT_DIR = REPO_ROOT / "only_1995_and_greater_analysis/output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
try:
    from google.colab import files
    uploaded = files.upload()
    if uploaded:
        DATA_PATH = pathlib.Path(next(iter(uploaded)))
except ImportError:
    pass

df_raw = pd.read_excel(DATA_PATH)
package_names = ["pandas", "numpy", "scipy", "matplotlib", "seaborn", "openpyxl"]
package_versions = pd.DataFrame({
    "Package": package_names,
    "Version": [importlib.metadata.version(name) for name in package_names]
})
print(f"Loaded {df_raw.shape[0]:,} campaign-year rows across {df_raw['id'].nunique():,} campaign IDs")
print(f"Workbook: {DATA_PATH}")
display(package_versions)

# %% [markdown]
# ## 2. Cleaning and post-1994 eligibility
#
# **Requested prompt:** “Replace -99 with NaN”; group one row per campaign by campaign ID; include campaigns ending after 1994 and exclude those ending in 1994 or earlier.
#
# **Code explanation:** Replaces sentinel values, converts analysis columns to numeric, identifies each campaign's latest observed year, and filters the working table to campaigns whose latest observed year is 1995 or later. The complete cleaned source copy remains available as `df_all_clean` for traceability; downstream statistics use only eligible IDs.
#
# **Assumptions and flags:** Campaign end year is the maximum observed year for that ID, not an official end-date field. A campaign with an observed year after 1994 is included even if it began earlier. This means its campaign-level mean can include annual rows from before 1995; only campaigns whose ending year is 1994 or earlier are dropped. If you intend to exclude pre-1995 rows within a campaign as well, that would be a different filter.
#
# %%
df_all_clean = df_raw.copy()
df_all_clean = df_all_clean.replace([-99, "-99"], np.nan)
for column in ["year", "id", "fatalities_high", "success", "flank_response", "violent_flank", "camp_size"]:
    df_all_clean[column] = pd.to_numeric(df_all_clean[column], errors="coerce")

campaign_end_year_all = (df_all_clean.dropna(subset=["id", "year"])
                         .groupby("id")["year"].max())
eligible_ids = campaign_end_year_all[campaign_end_year_all > 1994].index
df = df_all_clean.loc[df_all_clean["id"].isin(eligible_ids)].copy()
print(f"-99 values remaining: {int((df_all_clean == -99).sum().sum())}")
print(f"Campaigns ending after 1994 retained: {len(eligible_ids):,}")
print(f"Campaign-year rows retained: {len(df):,}")
print(f"Missing fatalities_high in retained rows: {int(df['fatalities_high'].isna().sum())}")
display(df[["id", "year", "fatalities_high", "success", "flank_response", "violent_flank", "camp_size"]].head())

# %% [markdown]
# ## 3. Descriptive graphs
#
# **Requested prompt:** Complete the prior campaign-level descriptive analyses, but use average fatalities instead of sums and drop campaigns ending in 1994 or earlier. Include the earlier period/year analysis and campaign-group violin plots, plus the duration analysis in this same notebook.
#
# **Code explanation:** Creates exactly one record per campaign ID with the mean of its available `fatalities_high` annual observations. It then plots the mean campaign estimate by campaign end year with 95% confidence intervals, and displays the post-1994 end-year cohorts in a violin plot. Campaign-group violin plots follow for flank response, violent-flank status, and campaign size.
#
# **Assumptions and flags:** The requested pre-1995 versus post-1994 Welch comparison cannot be calculated after campaigns ending by 1994 are removed; it is not reported. The end-year plots describe variation only within the retained post-1994 campaigns. Cohort boundaries (1995–1999, 2000–2009, 2010 onward) are descriptive. The campaign outcome is the arithmetic mean of available annual estimates, so it represents a typical observed campaign-year estimate rather than total campaign fatalities. Campaigns spanning the cutoff are retained if they end after 1994, and their means use all observed campaign-year rows. Category codes are assigned by modal valid value per campaign; ties choose the lowest code.
#
# %%
# Build one campaign-level average fatality estimate, observed year span, and duration per ID.
campaign_mean_fatalities = (df.dropna(subset=["id", "fatalities_high"])
                            .groupby("id")["fatalities_high"].mean()
                            .rename("fatalities_high"))
campaign_start_year = (df.dropna(subset=["id", "year"]).groupby("id")["year"].min()
                       .rename("campaign_start_year"))
campaign_end_year = (df.dropna(subset=["id", "year"]).groupby("id")["year"].max()
                     .rename("campaign_end_year"))
campaign_data = pd.concat([campaign_mean_fatalities, campaign_start_year, campaign_end_year], axis=1).dropna().reset_index()
campaign_data["duration_years"] = campaign_data["campaign_end_year"] - campaign_data["campaign_start_year"] + 1
campaign_data["log_adjusted_fatalities"] = np.log1p(campaign_data["fatalities_high"])
print(f"Eligible campaigns with average fatalities and observed year spans: {len(campaign_data):,}")
print("Every campaign contributes one mean fatality estimate regardless of number of observed years.")

# Annual end-year mean with a two-sided 95% t confidence interval.
end_year_rows = []
for end_year, values in campaign_data.groupby("campaign_end_year")["fatalities_high"]:
    mean_value = values.mean()
    if len(values) > 1:
        standard_error = stats.sem(values)
        critical = stats.t.ppf(0.975, len(values) - 1)
        lower, upper = mean_value - critical * standard_error, mean_value + critical * standard_error
    else:
        lower, upper = mean_value, mean_value
    end_year_rows.append({"Campaign end year": int(end_year), "Mean campaign average": mean_value,
                          "Lower 95% CI": lower, "Upper 95% CI": upper, "Campaign count": len(values)})
end_year_summary = pd.DataFrame(end_year_rows).sort_values("Campaign end year")
display(end_year_summary)
fig, ax = plt.subplots(figsize=(9.0, 4.8))
ax.errorbar(end_year_summary["Campaign end year"], end_year_summary["Mean campaign average"],
            yerr=[end_year_summary["Mean campaign average"] - end_year_summary["Lower 95% CI"],
                  end_year_summary["Upper 95% CI"] - end_year_summary["Mean campaign average"]],
            fmt="o-", color=RUST, ecolor=BLUE, capsize=3, markersize=4, linewidth=1.4)
ax.set_xlabel("Campaign end year (latest observed year)")
ax.set_ylabel("Mean campaign-average Peak Fatality Estimate")
ax.set_title("Campaign fatality averages by end year", loc="left", pad=24)
ax.text(0, 1.02, "Post-1994 campaigns only; bars show 95% t confidence intervals; labels give campaign counts",
        transform=ax.transAxes, color=MUTED, fontsize=8, va="bottom")
for _, row in end_year_summary.iterrows():
    ax.annotate(str(int(row["Campaign count"])), (row["Campaign end year"], row["Mean campaign average"]),
                xytext=(0, 6), textcoords="offset points", ha="center", fontsize=7, color=MUTED)
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "01_mean_fatalities_by_end_year_ci.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

# Post-1994 cohorts replace the unidentifiable pre/post split after filtering.
cohort_conditions = [campaign_data["campaign_end_year"].between(1995, 1999),
                    campaign_data["campaign_end_year"].between(2000, 2009),
                    campaign_data["campaign_end_year"] >= 2010]
cohort_labels = ["1995–1999", "2000–2009", "2010+"]
campaign_data["End-year cohort"] = np.select(cohort_conditions, cohort_labels, default="Other post-1994")
cohort_order = [label for label in cohort_labels if label in campaign_data["End-year cohort"].values]
cohort_order += ["Other post-1994"] if "Other post-1994" in campaign_data["End-year cohort"].values else []
cohort_counts = campaign_data["End-year cohort"].value_counts().reindex(cohort_order)
print("Post-1994 end-year cohort counts (one row per campaign):")
display(cohort_counts.rename("Campaign count").to_frame())
cohort_palette = {label: PALETTE[index] for index, label in enumerate(cohort_order)}
fig, ax = plt.subplots(figsize=(8.0, 4.8))
sns.violinplot(data=campaign_data, x="End-year cohort", y="log_adjusted_fatalities", order=cohort_order,
               hue="End-year cohort", hue_order=cohort_order, palette=cohort_palette,
               dodge=False, legend=False, inner="quartile", cut=0, linewidth=1.0, ax=ax)
for violin_body in ax.collections:
    if isinstance(violin_body, PolyCollection):
        violin_body.set_alpha(0.32)
sns.stripplot(data=campaign_data, x="End-year cohort", y="log_adjusted_fatalities", order=cohort_order,
              hue="End-year cohort", hue_order=cohort_order, palette=cohort_palette,
              dodge=False, alpha=0.48, size=2.5, jitter=0.13, legend=False, ax=ax)
cohort_means = campaign_data.groupby("End-year cohort")["log_adjusted_fatalities"].mean().reindex(cohort_order)
ax.scatter(np.arange(len(cohort_order)), cohort_means.values, marker="o", s=60, facecolor="white",
           edgecolor=INK, linewidth=1.0, zorder=5)
cohort_handles = [Patch(facecolor=cohort_palette[label], label=label) for label in cohort_order]
cohort_handles.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white", markeredgecolor=INK, label="Mean"))
ax.legend(handles=cohort_handles, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
ax.set_title("Average fatalities by campaign end-year cohort", loc="left", pad=24)
ax.text(0, 1.02, "Each dot is one campaign; quartiles and translucent individual points are shown",
        transform=ax.transAxes, color=MUTED, fontsize=8, va="bottom")
ax.set_xlabel("Campaign end-year cohort")
ax.set_ylabel("log(1 + campaign-average fatalities_high)")
ax.tick_params(axis="x", rotation=8)
ax.grid(axis="x", visible=False)
fig.subplots_adjust(left=0.12, right=0.73, bottom=0.16, top=0.82)
fig.savefig(OUTPUT_DIR / "02_end_year_cohort_violin.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

category_specs = {
    "flank_response": {
        "title": "Average fatality estimates by flank response", "short_title": "Flank response",
        "labels": {0: "No violent flank", 1: "Nonviolent discipline", 2: "Toleration of violent flank", 3: "Internal disagreement"}
    },
    "violent_flank": {
        "title": "Average fatality estimates by violent-flank status", "short_title": "Violent-flank status",
        "labels": {0: "Primarily violent campaign", 1: "No violent flank", 2: "Violent flank"}
    },
    "camp_size": {
        "title": "Average fatality estimates by campaign size", "short_title": "Campaign size",
        "labels": {0: "1–999", 1: "1,000–9,999", 2: "10,000–99,999",
                   3: "100,000–499,999", 4: "500,000–1 million", 5: "At least 1 million"}
    }
}
for column, spec in category_specs.items():
    category_counts = (df.dropna(subset=["id", column])
                         .groupby(["id", column]).size()
                         .reset_index(name="year_count")
                         .sort_values(["id", "year_count", column], ascending=[True, False, True]))
    category_modes = category_counts.drop_duplicates("id").set_index("id")[column]
    campaign_data[column] = campaign_data["id"].map(category_modes)

campaign_data["Duration group"] = np.select(
    [campaign_data["duration_years"] == 1,
     campaign_data["duration_years"].between(2, 3),
     campaign_data["duration_years"].between(4, 8)],
    ["1 year", "2–3 years", "4–8 years"], default="9+ years")
duration_code_labels = {0: "1 year", 1: "2–3 years", 2: "4–8 years", 3: "9+ years"}
duration_code_map = {label: code for code, label in duration_code_labels.items()}
campaign_data["duration_group_code"] = campaign_data["Duration group"].map(duration_code_map)

campaign_data["binned_campaign_size"] = np.where(
    campaign_data["camp_size"].isna(), np.nan,
    np.where(campaign_data["camp_size"] < 2, 0, 1)
)
binned_size_labels = {0: "Less than 10,000", 1: "10,000 or greater"}
category_specs["duration_group_code"] = {
    "title": "Average fatalities by campaign duration", "short_title": "Campaign duration",
    "labels": duration_code_labels,
}
campaign_size_counts = campaign_data["binned_campaign_size"].map(binned_size_labels).value_counts().reindex(
    ["Less than 10,000", "10,000 or greater"]
)
print("Campaign-size subgroup counts (one modal category per campaign):")
display(campaign_size_counts.rename("Campaign count").to_frame())

for column, spec in category_specs.items():
    analysis = campaign_data.dropna(subset=[column, "fatalities_high"]).copy()
    analysis[column] = analysis[column].astype(int)
    observed_codes = sorted(analysis[column].unique())
    analysis["log_adjusted_fatalities"] = np.log1p(analysis["fatalities_high"])
    analysis["Category"] = analysis[column].map(spec["labels"])
    plot_order = [spec["labels"].get(code, str(code)) for code in observed_codes]
    group_palette = {label: PALETTE[index % len(PALETTE)] for index, label in enumerate(plot_order)}

    fig, ax = plt.subplots(figsize=(max(8.2, len(plot_order) * 2.0), 5.8))
    sns.violinplot(data=analysis, x="Category", y="log_adjusted_fatalities", order=plot_order,
                   hue="Category", hue_order=plot_order, palette=group_palette,
                   dodge=False, legend=False, inner="quartile", cut=0, linewidth=1.0, ax=ax)
    for violin_body in ax.collections:
        if isinstance(violin_body, PolyCollection):
            violin_body.set_alpha(0.35)
    sns.stripplot(data=analysis, x="Category", y="log_adjusted_fatalities", order=plot_order,
                  hue="Category", hue_order=plot_order, palette=group_palette, dodge=False,
                  alpha=0.48, size=2.7, jitter=0.13, legend=False, ax=ax)
    category_means = analysis.groupby("Category")["log_adjusted_fatalities"].mean().reindex(plot_order)
    ax.scatter(np.arange(len(plot_order)), category_means.values, marker="o", s=62,
               facecolor="white", edgecolor=INK, linewidth=1.0, zorder=5)
    legend_handles = [Patch(facecolor=group_palette[label], label=label) for label in plot_order]
    legend_handles.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
                                 markeredgecolor=INK, label="Mean"))
    ax.legend(handles=legend_handles, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
    fig.suptitle(spec["title"], x=0.08, y=0.99, ha="left", fontsize=17, fontweight="bold")
    fig.text(0.08, 0.90, f"{len(analysis)} campaigns; quartiles shown; white circles mark means",
             ha="left", color=MUTED, fontsize=9)
    ax.set_xlabel("")
    ax.set_ylabel("log(1 + campaign-average fatalities_high)")
    ax.tick_params(axis="x", labelsize=8, rotation=12 if len(plot_order) >= 4 else 0)
    ax.grid(axis="x", visible=False)
    fig.subplots_adjust(left=0.10, right=0.71, bottom=0.20, top=0.82)
    fig.savefig(OUTPUT_DIR / f"03_{column}_violin.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
    plt.show()
    plt.close(fig)

# %% [markdown]
# ## 4. Pairwise comparisons
#
# **Requested prompt:** Compare every pair of flank-response, violent-flank, binned campaign-size, and campaign-duration subgroups. Report both means, their difference, standard error, two-tailed Welch p-value, Bonferroni-adjusted p-value, and create separate paired violin and mean/CI plots. Save the table as an image and Excel file.
#
# **Code explanation:** Uses one campaign-level average fatality estimate per campaign. Violin plots use log1p values for readability; tests and confidence intervals use the raw campaign averages. Bonferroni adjustments are made within each comparison family, and family sizes are printed above the table. Duration groups are 1 year, 2–3, 4–8, and 9+ observed years.
#
# **Assumptions and flags:** Campaigns are independent observations and Welch tests allow unequal variances. A family is the set of pairwise comparisons for one factor, with m equal to the number of valid pairs in that factor; adjusted p = min(raw p × m, 1). Families are flank response, violent-flank status, binned size, and duration. Means and tests are sensitive to outliers and small groups. Duration is the inclusive span from first to last observed year; gaps count toward duration. Campaigns can change their group code over time; the modal valid campaign code is used, with ties assigned to the lower code. Campaigns spanning the 1994 cutoff remain eligible when their last observed year is after 1994.
#
# %%

alpha = 0.05
pairwise_specs = {column: category_specs[column] for column in ["flank_response", "violent_flank"]}
pairwise_specs["binned_campaign_size"] = {
    "title": "Average fatality estimates by binned campaign size",
    "short_title": "Binned campaign size",
    "labels": binned_size_labels,
}
pairwise_specs["duration_group_code"] = {
    "title": "Average fatalities by campaign duration",
    "short_title": "Campaign duration",
    "labels": duration_code_labels,
}
pairwise_rows = []
for column, spec in pairwise_specs.items():
    analysis = campaign_data.dropna(subset=[column, "fatalities_high"]).copy()
    analysis[column] = analysis[column].astype(int)
    observed_codes = sorted(analysis[column].unique())
    family_rows = []
    for index_a, code_a in enumerate(observed_codes):
        values_a = analysis.loc[analysis[column] == code_a, "fatalities_high"]
        for code_b in observed_codes[index_a + 1:]:
            values_b = analysis.loc[analysis[column] == code_b, "fatalities_high"]
            pair_test = stats.ttest_ind(values_a, values_b, equal_var=False,
                                        alternative="two-sided", nan_policy="omit")
            variance_term_a = values_a.var(ddof=1) / len(values_a)
            variance_term_b = values_b.var(ddof=1) / len(values_b)
            standard_error_difference = np.sqrt(variance_term_a + variance_term_b)
            label_a = spec["labels"].get(code_a, str(code_a))
            label_b = spec["labels"].get(code_b, str(code_b))
            family_rows.append({
                "Factor": column,
                "Code first": code_a,
                "Code second": code_b,
                "Comparison": f"{spec['short_title']}: {label_a} vs {label_b}",
                "Mean fatalities (first group)": values_a.mean(),
                "Mean fatalities (second group)": values_b.mean(),
                "Difference in means (first − second)": values_a.mean() - values_b.mean(),
                "Standard error of difference": standard_error_difference,
                "Two-tailed p-value": pair_test.pvalue,
            })
    number_of_family_tests = len(family_rows)
    for row in family_rows:
        row["Bonferroni-adjusted p-value"] = min(row["Two-tailed p-value"] * number_of_family_tests, 1.0)
        pairwise_rows.append(row)
    print(f"Bonferroni family size for {spec['short_title']}: m={number_of_family_tests}")

pairwise_table = pd.DataFrame(pairwise_rows)
adjusted_p_header = "Bonferroni-adjusted p-value (α/m)"
pairwise_display = pairwise_table.drop(columns=["Factor", "Code first", "Code second"]).rename(
    columns={"Bonferroni-adjusted p-value": adjusted_p_header}
)
print(f"Pairwise Welch comparisons: {len(pairwise_display)}")
print("Bonferroni adjustment is within each grouping family.")
display(pairwise_display.round(6))
print("In the exported table image and Excel file, italics indicate raw p < .05; bold indicates Bonferroni-adjusted p < .05.")

# Save the full numeric table to Excel and apply row styles based on significance thresholds.
excel_path = OUTPUT_DIR / "pairwise_comparisons.xlsx"
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    pairwise_display.to_excel(writer, index=False, sheet_name="Pairwise comparisons")
from openpyxl import load_workbook
from openpyxl.styles import Alignment
excel_workbook = load_workbook(excel_path)
excel_sheet = excel_workbook["Pairwise comparisons"]
for excel_row, (_, row) in enumerate(pairwise_display.iterrows(), start=2):
    for excel_cell in excel_sheet[excel_row]:
        excel_cell.font = excel_cell.font.copy(
            italic=row["Two-tailed p-value"] < alpha,
            bold=row[adjusted_p_header] < alpha,
        )
excel_sheet.column_dimensions["G"].width = 44
excel_sheet.column_dimensions["A"].width = 48
excel_sheet.row_dimensions[1].height = 34
for excel_cell in excel_sheet[1]:
    excel_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
excel_workbook.save(excel_path)

# Render the complete table with significance styling.
table_rows = []
for _, row in pairwise_display.iterrows():
    table_rows.append([
        row["Comparison"],
        f"{row['Mean fatalities (first group)']:,.1f}",
        f"{row['Mean fatalities (second group)']:,.1f}",
        f"{row['Difference in means (first − second)']:,.1f}",
        f"{row['Standard error of difference']:,.1f}",
        f"{row['Two-tailed p-value']:.4g}",
        f"{row[adjusted_p_header]:.4g}",
    ])
fig, ax = plt.subplots(figsize=(18, max(5.8, len(table_rows) * 0.48)))
ax.axis("off")
fig.suptitle("Pairwise comparisons of campaign-average fatality estimates", x=0.035, y=0.99,
             ha="left", fontsize=17, fontweight="bold")
fig.text(0.035, 0.92, "Two-sided Welch tests; adjusted p = min(p×m, 1). Italics: raw p < .05; bold: adjusted p < .05",
         ha="left", color=MUTED, fontsize=9)
table = ax.table(cellText=table_rows,
                 colLabels=["Comparison", "First-group mean", "Second-group mean", "Mean difference",
                            "SE difference", "Two-tailed p", adjusted_p_header],
                 colWidths=[0.27, 0.12, 0.12, 0.14, 0.12, 0.10, 0.13],
                 cellLoc="left", loc="center")
table.auto_set_font_size(False)
table.set_fontsize(7.2)
table.scale(1, 1.22)
for (row_index, column_index), cell in table.get_celld().items():
    cell.set_edgecolor(GRID)
    if row_index == 0:
        cell.set_facecolor(RUST)
        cell.set_text_props(color="white", weight="bold")
    else:
        result_row = pairwise_display.iloc[row_index - 1]
        cell.set_facecolor("#F1E8E2" if row_index % 2 == 0 else PAPER)
        cell.set_text_props(color=INK,
                            style="italic" if result_row["Two-tailed p-value"] < alpha else "normal",
                            weight="bold" if result_row[adjusted_p_header] < alpha else "normal")
fig.subplots_adjust(left=0.02, right=0.98, top=0.87, bottom=0.05)
fig.savefig(OUTPUT_DIR / "04_pairwise_comparisons.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

# Produce one paired violin and one two-group CI number line per comparison.
for column, spec in pairwise_specs.items():
    family_plot = pairwise_table.loc[pairwise_table["Factor"] == column].copy()
    group_codes = sorted(campaign_data[column].dropna().astype(int).unique())
    factor_palette = {spec["labels"].get(code, str(code)): PALETTE[index % len(PALETTE)]
                      for index, code in enumerate(group_codes)}
    for _, row in family_plot.iterrows():
        code_a = int(row["Code first"])
        code_b = int(row["Code second"])
        label_a = spec["labels"].get(code_a, str(code_a))
        label_b = spec["labels"].get(code_b, str(code_b))
        pair_order = [label_a, label_b]
        pair_palette = {label: factor_palette[label] for label in pair_order}
        pair_data = campaign_data.loc[campaign_data[column].isin([code_a, code_b])].copy()
        pair_data["Category"] = pair_data[column].map(spec["labels"])
        pair_data["log_adjusted_fatalities"] = np.log1p(pair_data["fatalities_high"])
        fig, ax = plt.subplots(figsize=(7.5, 5.0))
        sns.violinplot(data=pair_data, x="Category", y="log_adjusted_fatalities", order=pair_order,
                       hue="Category", hue_order=pair_order, palette=pair_palette,
                       dodge=False, legend=False, inner="quartile", cut=0, linewidth=0.9, ax=ax)
        for violin_body in ax.collections:
            if isinstance(violin_body, PolyCollection):
                violin_body.set_alpha(0.34)
        sns.stripplot(data=pair_data, x="Category", y="log_adjusted_fatalities", order=pair_order,
                      hue="Category", hue_order=pair_order, palette=pair_palette, dodge=False,
                      alpha=0.48, size=2.7, jitter=0.13, legend=False, ax=ax)
        pair_means = pair_data.groupby("Category")["log_adjusted_fatalities"].mean().reindex(pair_order)
        ax.scatter([0, 1], pair_means.values, marker="o", s=58, facecolor="white",
                   edgecolor=INK, linewidth=0.9, zorder=5)
        violin_legend = [Patch(facecolor=pair_palette[label], label=label) for label in pair_order]
        violin_legend.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
                                    markeredgecolor=INK, label="Mean"))
        ax.legend(handles=violin_legend, frameon=False, loc="center left",
                  bbox_to_anchor=(1.02, 0.5), fontsize=8)
        fig.suptitle(f"{label_a} vs {label_b}", x=0.09, y=0.99, ha="left", fontsize=16, fontweight="bold")
        fig.text(0.09, 0.90, f"{spec['short_title']}; log-adjusted campaign averages; quartiles, mean, and individual campaigns",
                 ha="left", color=MUTED, fontsize=8.5)
        ax.set_xlabel("")
        ax.set_ylabel("log(1 + campaign-average fatalities_high)")
        ax.tick_params(axis="x", labelrotation=12, labelsize=8)
        ax.grid(axis="x", visible=False)
        fig.subplots_adjust(left=0.13, right=0.72, bottom=0.16, top=0.82)
        fig.savefig(OUTPUT_DIR / f"05_pairwise_violin_{column}_{code_a}_vs_{code_b}.png",
                    dpi=180, bbox_inches="tight", facecolor=PAPER)
        plt.show()
        plt.close(fig)

        values_by_code = [campaign_data.loc[campaign_data[column] == code, "fatalities_high"] for code in [code_a, code_b]]
        means = [values.mean() for values in values_by_code]
        lowers = []
        uppers = []
        for values, mean_value in zip(values_by_code, means):
            if len(values) > 1:
                ci_se = stats.sem(values)
                ci_critical = stats.t.ppf(0.975, len(values) - 1)
                lowers.append(mean_value - ci_critical * ci_se)
                uppers.append(mean_value + ci_critical * ci_se)
            else:
                lowers.append(mean_value)
                uppers.append(mean_value)
        fig, ax = plt.subplots(figsize=(8.0, 2.6))
        y_positions = [0.32, 0.68]
        for index, label in enumerate(pair_order):
            mean_thousands = means[index] / 1000
            lower_thousands = lowers[index] / 1000
            upper_thousands = uppers[index] / 1000
            ax.errorbar(mean_thousands, y_positions[index],
                        xerr=[[mean_thousands - lower_thousands], [upper_thousands - mean_thousands]],
                        fmt="o", color=factor_palette[label], ecolor=factor_palette[label],
                        capsize=4, markersize=6, linewidth=1.5)
        ax.set_yticks(y_positions)
        ax.set_yticklabels(pair_order, fontsize=8)
        ax.set_ylim(0.16, 0.84)
        ax.set_xlabel("Mean campaign average fatalities_high (thousands), with 95% t confidence interval")
        ax.set_ylabel("")
        ci_legend = [Line2D([0], [0], marker="o", color=factor_palette[label], linestyle="", label=label)
                     for label in pair_order]
        ax.legend(handles=ci_legend, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
        ax.grid(axis="y", visible=False)
        fig.suptitle(f"Mean fatalities: {label_a} vs {label_b}", x=0.09, y=0.99,
                     ha="left", fontsize=14, fontweight="bold")
        fig.text(0.09, 0.86, f"{spec['short_title']}; each row is one subgroup mean and its CI",
                 ha="left", color=MUTED, fontsize=8)
        fig.subplots_adjust(left=0.28, right=0.72, bottom=0.22, top=0.76)
        fig.savefig(OUTPUT_DIR / f"06_pairwise_ci_{column}_{code_a}_vs_{code_b}.png",
                    dpi=180, bbox_inches="tight", facecolor=PAPER)
        plt.show()
        plt.close(fig)
