# %% [markdown]
# ## 1. Data upload and package installation
#
# **Requested prompt:** Add a pairwise analysis and a violin chart of summed fatalities by campaign duration. Keep this analysis separate from the existing repository analysis.
#
# **Code explanation:** Imports the same pinned packages used by the main analysis, reports their installed versions, and loads the NAVCO workbook. In Colab, it offers file upload; locally, it reads `data/NAVCO2-1_ForPublication.xlsx` from the repository root.
#
# **Assumptions:** The workbook contains campaign-year rows with `id`, `year`, and `fatalities_high`. The source workbook is supplied separately and is not copied into this new analysis folder or committed to GitHub.
#
# %%
# To install the versions listed in ../requirements.txt, uncomment and run:
# %pip install -r requirements.txt

import pathlib
import importlib.metadata
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import seaborn as sns
from scipy import stats
from IPython.display import display
from openpyxl import load_workbook
from openpyxl.styles import Alignment

INK = "#3A3532"
MUTED = "#746A64"
PAPER = "#FAF7F3"
GRID = "#E7DCD5"
BLUE = "#4C6572"
RUST = "#B24C2F"
PALETTE = [BLUE, RUST, "#E69F00", "#009E73"]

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

DATA_PATH = pathlib.Path("data/NAVCO2-1_ForPublication.xlsx")
OUTPUT_DIR = pathlib.Path("alternative_summing/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
try:
    from google.colab import files
    uploaded = files.upload()
    if uploaded:
        DATA_PATH = pathlib.Path(next(iter(uploaded)))
except ImportError:
    pass

df_raw = pd.read_excel(DATA_PATH)
package_names = ["pandas", "numpy", "scipy", "matplotlib", "seaborn", "openpyxl", "ipython"]
package_versions = pd.DataFrame({
    "Package": package_names,
    "Version": [importlib.metadata.version(name) for name in package_names]
})
print(f"Loaded {df_raw.shape[0]:,} campaign-year rows across {df_raw['id'].nunique():,} campaign IDs")
print(f"Workbook: {DATA_PATH}")
display(package_versions)

# %% [markdown]
# ## 2. Cleaning and campaign duration
#
# **Requested prompt:** Group by campaign ID and analyze summed fatalities against duration of campaign.
#
# **Code explanation:** Replaces `-99` with missing values, converts the required fields to numeric, and creates one row per campaign. It sums nonmissing annual `fatalities_high`, uses the minimum and maximum observed `year` for the campaign span, and calculates inclusive observed-year duration (`last year - first year + 1`).
#
# **Assumptions and flags:** This span is a proxy for campaign duration, not an exact start-to-end date duration. Missing years within the span are counted as part of the duration. The sum assumes annual fatality estimates are distinct, non-overlapping amounts; if they are cumulative or overlap, the total may double-count. Duration bands use distribution cut points (1, 3, and 8 years) to make four interpretable groups; ties at cut points remain in the lower band.
#
# %%
df = df_raw.copy()
df = df.replace([-99, "-99"], np.nan)
for column in ["id", "year", "fatalities_high"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

campaign_totals = (df.dropna(subset=["id", "fatalities_high"])
                     .groupby("id")["fatalities_high"].sum(min_count=1)
                     .rename("summed_fatalities_high"))
campaign_starts = (df.dropna(subset=["id", "year"])
                     .groupby("id")["year"].min()
                     .rename("first_observed_year"))
campaign_ends = (df.dropna(subset=["id", "year"])
                   .groupby("id")["year"].max()
                   .rename("last_observed_year"))
campaign_duration = pd.concat([campaign_totals, campaign_starts, campaign_ends], axis=1).dropna().reset_index()
campaign_duration["duration_years"] = (campaign_duration["last_observed_year"]
                                        - campaign_duration["first_observed_year"] + 1)

duration_labels = ["1 year", "2–3 years", "4–8 years", "9+ years"]
campaign_duration["Duration group"] = np.select(
    [campaign_duration["duration_years"] == 1,
     campaign_duration["duration_years"].between(2, 3),
     campaign_duration["duration_years"].between(4, 8)],
    duration_labels[:3],
    default=duration_labels[3],
)
campaign_duration["log_adjusted_fatalities"] = np.log1p(campaign_duration["summed_fatalities_high"])

print(f"Campaigns with summed fatalities and observed-year spans: {len(campaign_duration)}")
print("Duration group counts (one row per campaign):")
display(campaign_duration["Duration group"].value_counts().reindex(duration_labels).rename("Campaign count").to_frame())
print("Duration quartiles:")
display(campaign_duration["duration_years"].quantile([0.25, 0.50, 0.75]).rename("Observed duration years").to_frame())

# %% [markdown]
# ## 3. Descriptive graph
#
# **Requested prompt:** Create a violin chart looking at summed fatalities and duration of campaign.
#
# **Code explanation:** Plots `log1p` of the summed campaign fatality estimate by duration group. Violin interiors show quartiles, translucent fills keep individual jittered campaign points visible, and white circles mark group means. Colors are consistent with the repository's editorial palette and the legend sits to the right.
#
# **Assumptions:** Each dot represents one campaign's summed annual estimate. The log transform is only for display; pairwise tests below use the raw summed estimates and compare arithmetic means.
#
# %%
duration_order = duration_labels

duration_palette = {label: PALETTE[index] for index, label in enumerate(duration_order)}
fig, ax = plt.subplots(figsize=(9.0, 5.0))
sns.violinplot(data=campaign_duration, x="Duration group", y="log_adjusted_fatalities",
               order=duration_order, hue="Duration group", hue_order=duration_order,
               palette=duration_palette, dodge=False, legend=False,
               inner="quartile", cut=0, linewidth=1.0, ax=ax)
for violin_body in ax.collections:
    if isinstance(violin_body, PolyCollection):
        violin_body.set_alpha(0.34)
sns.stripplot(data=campaign_duration, x="Duration group", y="log_adjusted_fatalities",
              order=duration_order, hue="Duration group", hue_order=duration_order,
              palette=duration_palette, dodge=False, alpha=0.48, size=2.8,
              jitter=0.13, legend=False, ax=ax)
duration_means = campaign_duration.groupby("Duration group")["log_adjusted_fatalities"].mean().reindex(duration_order)
ax.scatter(np.arange(len(duration_order)), duration_means.values, marker="o", s=62,
           facecolor="white", edgecolor=INK, linewidth=1.0, zorder=5)
legend_handles = [Patch(facecolor=duration_palette[label], label=label) for label in duration_order]
legend_handles.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
                             markeredgecolor=INK, label="Mean"))
ax.legend(handles=legend_handles, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
fig.suptitle("Summed fatalities by campaign duration", x=0.08, y=0.99, ha="left", fontsize=17, fontweight="bold")
fig.text(0.08, 0.90, "Each dot is one campaign; violin quartiles and white-circle log-scale means are shown",
         ha="left", color=MUTED, fontsize=9)
ax.set_xlabel("Campaign duration (inclusive observed-year span)")
ax.set_ylabel("log(1 + summed annual Peak Fatality Estimate)")
ax.tick_params(axis="x", labelsize=9, rotation=8)
ax.grid(axis="x", visible=False)
fig.subplots_adjust(left=0.11, right=0.75, bottom=0.17, top=0.82)
fig.savefig(OUTPUT_DIR / "summed_fatalities_by_duration_violin.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

# %% [markdown]
# ## 4. Pairwise duration comparisons
#
# **Requested prompt:** Do pairwise testing of summed fatalities across campaign-duration groups.
#
# **Code explanation:** Runs a two-sided Welch t-test for each of the six pairs of duration groups, reports both arithmetic means, their difference, its standard error, raw p-value, and Bonferroni-adjusted p-value. The adjustment uses `m=6` for this one family. The results are displayed in the notebook and saved as an Excel file, CSV file, and styled PNG table.
#
# **Assumptions and flags:** Campaigns are treated as independent observations; Welch's test allows unequal group variances. Tests use raw summed fatalities, while the violin plot uses `log1p` for display. Small or skewed subgroups can yield unstable means and standard errors. The duration category cut points are descriptive choices, so results may differ under other duration groupings.
#
# %%
alpha = 0.05
pairwise_rows = []
for index_a, group_a in enumerate(duration_order):
    values_a = campaign_duration.loc[campaign_duration["Duration group"] == group_a, "summed_fatalities_high"]
    for group_b in duration_order[index_a + 1:]:
        values_b = campaign_duration.loc[campaign_duration["Duration group"] == group_b, "summed_fatalities_high"]
        pair_result = stats.ttest_ind(values_a, values_b, equal_var=False,
                                      alternative="two-sided", nan_policy="omit")
        mean_a = values_a.mean()
        mean_b = values_b.mean()
        se_difference = np.sqrt(values_a.var(ddof=1) / len(values_a)
                                + values_b.var(ddof=1) / len(values_b))
        pairwise_rows.append({
            "Comparison": f"{group_a} vs {group_b}",
            "Mean summed fatalities (first group)": mean_a,
            "Mean summed fatalities (second group)": mean_b,
            "Difference in means (first − second)": mean_a - mean_b,
            "Standard error of difference": se_difference,
            "Two-tailed p-value": pair_result.pvalue,
        })

pairwise_duration = pd.DataFrame(pairwise_rows)
number_of_tests = len(pairwise_duration)
print(f"Duration comparison family size: m={number_of_tests}")
pairwise_duration["Bonferroni-adjusted p-value (α/m; m=6)"] = np.minimum(
    pairwise_duration["Two-tailed p-value"] * number_of_tests, 1.0
)
display(pairwise_duration.round(6))

excel_path = OUTPUT_DIR / "duration_pairwise_comparisons.xlsx"
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    pairwise_duration.to_excel(writer, index=False, sheet_name="Duration pairwise")
workbook = load_workbook(excel_path)
worksheet = workbook["Duration pairwise"]
for excel_row, (_, row) in enumerate(pairwise_duration.iterrows(), start=2):
    for cell in worksheet[excel_row]:
        cell.font = cell.font.copy(
            italic=row["Two-tailed p-value"] < alpha,
            bold=row["Bonferroni-adjusted p-value (α/m; m=6)"] < alpha,
        )
worksheet.column_dimensions["A"].width = 24
worksheet.column_dimensions["B"].width = 23
worksheet.column_dimensions["C"].width = 24
worksheet.column_dimensions["D"].width = 26
worksheet.column_dimensions["E"].width = 27
worksheet.column_dimensions["F"].width = 19
worksheet.column_dimensions["G"].width = 31
worksheet.row_dimensions[1].height = 32
for cell in worksheet[1]:
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
workbook.save(excel_path)
pairwise_duration.to_csv(OUTPUT_DIR / "duration_pairwise_comparisons.csv", index=False)

formatted_rows = []
for _, row in pairwise_duration.iterrows():
    formatted_rows.append([
        row["Comparison"],
        f"{row['Mean summed fatalities (first group)']:,.1f}",
        f"{row['Mean summed fatalities (second group)']:,.1f}",
        f"{row['Difference in means (first − second)']:,.1f}",
        f"{row['Standard error of difference']:,.1f}",
        f"{row['Two-tailed p-value']:.4g}",
        f"{row['Bonferroni-adjusted p-value (α/m; m=6)']:.4g}",
    ])
fig, ax = plt.subplots(figsize=(17, 5.6))
ax.axis("off")
fig.suptitle("Pairwise tests of summed fatalities by campaign duration", x=0.04, y=0.98,
             ha="left", fontsize=16, fontweight="bold")
fig.text(0.04, 0.91, "Two-sided Welch tests; Bonferroni correction for six duration-group comparisons (m=6)",
         ha="left", color=MUTED, fontsize=9)
table = ax.table(cellText=formatted_rows,
                 colLabels=["Comparison", "First-group mean", "Second-group mean", "Mean difference",
                            "SE difference", "Two-tailed p", "Bonferroni-adjusted p (α/m; m=6)"],
                 colWidths=[0.18, 0.14, 0.14, 0.15, 0.15, 0.10, 0.14],
                 cellLoc="left", loc="center")
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.35)
for (row_index, column_index), cell in table.get_celld().items():
    cell.set_edgecolor(GRID)
    if row_index == 0:
        cell.set_facecolor(RUST)
        cell.set_text_props(color="white", weight="bold")
    else:
        result = pairwise_duration.iloc[row_index - 1]
        cell.set_facecolor("#F1E8E2" if row_index % 2 == 0 else PAPER)
        cell.set_text_props(color=INK,
                            style="italic" if result["Two-tailed p-value"] < alpha else "normal",
                            weight="bold" if result["Bonferroni-adjusted p-value (α/m; m=6)"] < alpha else "normal")
fig.subplots_adjust(left=0.03, right=0.97, top=0.84, bottom=0.08)
fig.savefig(OUTPUT_DIR / "duration_pairwise_comparisons.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)
