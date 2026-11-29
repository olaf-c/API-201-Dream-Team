# %% [markdown]
# ## 1. Data upload and package installation
#
# **Requested prompt:** “Data upload” and “specify package versions.”
#
# **Code explanation:** Imports the pinned packages, reports their versions, and loads the NAVCO workbook. In Colab, the cell offers file upload; locally, it reads the workbook from data/.
#
# **Assumptions:** The workbook includes year, id, fatalities_high, success, flank_response, violent_flank, and camp_size. The upload contains one workbook. Figures are saved in the new repository-version output directory and displayed as the code runs.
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

DATA_PATH = pathlib.Path("data/NAVCO2-1_ForPublication.xlsx")
OUTPUT_DIR = pathlib.Path("output_113acfc")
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
# ## 2. Cleaning
#
# **Requested prompt:** “Replace -99 with NaN.”
#
# **Code explanation:** Copies the source dataframe, replaces numeric and text -99 sentinel values with missing values, and makes analysis columns numeric. The original dataframe remains unchanged.
#
# **Assumptions:** The codebook uses -99 to indicate missing or unavailable values. Empty spreadsheet cells are also missing. Each analysis drops rows missing required fields.
#
# %%
df = df_raw.copy()
df = df.replace([-99, "-99"], np.nan)
for column in ["year", "id", "fatalities_high", "success", "flank_response", "violent_flank", "camp_size"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

print(f"-99 values remaining: {int((df == -99).sum().sum())}")
print(f"Missing fatalities_high after cleaning: {int(df['fatalities_high'].isna().sum())}")
display(df[["id", "year", "fatalities_high", "success", "flank_response", "violent_flank", "camp_size"]].head())

# %% [markdown]
# ## 3. Descriptive graphs
#
# **Requested prompt:** Group campaigns by whether they ended in 1994 or before versus after 1994, compare their average fatalities_high, run a two-tailed t-test at alpha = 0.05, and produce a log-adjusted confidence-interval number line and violin plot. Also show group violins by flank response, violent-flank status, and campaign size.
#
# **Code explanation:** The year analysis first averages available annual fatality estimates within campaign ID, then assigns each campaign to a period based on its last observed year. It compares period means with a two-sided Welch t-test and plots log1p campaign means with 95% t confidence intervals and a violin plot. Group violins use one average per campaign and show quartiles, a white-circle mean, and translucent jittered points.
#
# **Assumptions:** Campaign end year means the latest observed nonmissing year for that campaign. 1994 belongs to the first period and post-1994 starts in 1995. The fatality outcome is each campaign's mean of observed campaign-year fatalities_high values; campaigns with no observed fatality estimate are excluded. Welch tests treat campaigns as independent and allow unequal variances. Group codes are assigned by the modal valid campaign-year value; ties go to the lowest code. Numerical codes use the descriptive labels below. Log adjustment is log(1+x), which retains zeros.
#
# %%
# Average observed fatalities within each campaign and classify each campaign by its last observed year.
campaign_end_year = df.dropna(subset=["id", "year"]).groupby("id")["year"].max().rename("campaign_end_year")
campaign_mean_fatalities = (df.dropna(subset=["id", "fatalities_high"])
                              .groupby("id")["fatalities_high"].mean().rename("fatalities_high"))
year_data = pd.concat([campaign_mean_fatalities, campaign_end_year], axis=1).dropna().reset_index()
year_data["Period"] = np.where(year_data["campaign_end_year"] <= 1994, "1994 or before", "After 1994")
period_order = ["1994 or before", "After 1994"]
values_before = year_data.loc[year_data["Period"] == period_order[0], "fatalities_high"]
values_after = year_data.loc[year_data["Period"] == period_order[1], "fatalities_high"]
avFatal_1994_and_before = values_before.mean()
avFatal_post_1994 = values_after.mean()
period_summary = year_data.groupby("Period")["fatalities_high"].agg(["count", "mean", "median", "std"]).reindex(period_order)
display(period_summary)
print(f"avFatal_1994_and_before = {avFatal_1994_and_before:,.3f}")
print(f"avFatal_post_1994 = {avFatal_post_1994:,.3f}")
print(f"Difference (before − after) = {avFatal_1994_and_before - avFatal_post_1994:,.3f}")
alpha = 0.05
welch_result = stats.ttest_ind(values_before, values_after, equal_var=False,
                               alternative="two-sided", nan_policy="omit")
print(f"Welch two-tailed test, H0: avFatal_1994_and_before − avFatal_post_1994 = 0; "
      f"t={welch_result.statistic:.4f}, df={welch_result.df:.2f}, p={welch_result.pvalue:.6g}, alpha={alpha}")
if welch_result.pvalue < alpha:
    print("Decision: reject H0 at alpha = 0.05.")
else:
    print("Decision: fail to reject H0 at alpha = 0.05.")

year_data["log_adjusted_fatalities"] = np.log1p(year_data["fatalities_high"])
period_ci_rows = []
for period in period_order:
    values = year_data.loc[year_data["Period"] == period, "log_adjusted_fatalities"]
    mean_value = values.mean()
    standard_error = stats.sem(values)
    critical_value = stats.t.ppf(0.975, len(values) - 1)
    period_ci_rows.append({"Period": period, "Mean": mean_value,
                           "Lower": mean_value - critical_value * standard_error,
                           "Upper": mean_value + critical_value * standard_error})
period_ci = pd.DataFrame(period_ci_rows)
fig, ax = plt.subplots(figsize=(8.0, 3.8))
for index, row in period_ci.iterrows():
    color = BLUE if row["Period"] == period_order[0] else RUST
    ax.errorbar(row["Mean"], index, xerr=[[row["Mean"] - row["Lower"]], [row["Upper"] - row["Mean"]]],
                fmt="o", color=color, ecolor=color, capsize=4, markersize=7, linewidth=1.6)
ax.set_yticks(range(len(period_ci)))
ax.set_yticklabels(period_ci["Period"])
ax.set_xlabel("Mean log(1 + Peak Fatality Estimate), with 95% t confidence interval")
ax.set_ylabel("")
fig.suptitle("Average fatalities by period", x=0.09, y=0.99, ha="left", fontsize=17, fontweight="bold")
fig.text(0.09, 0.90, "Horizontal intervals summarize campaign means; groups are based on campaign end year",
         ha="left", color=MUTED, fontsize=9)
ax.grid(axis="y", visible=False)
fig.subplots_adjust(left=0.25, right=0.95, bottom=0.14, top=0.82)
fig.savefig(OUTPUT_DIR / "01_year_mean_ci.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.0, 4.2))
period_palette = {period_order[0]: BLUE, period_order[1]: RUST}
sns.violinplot(data=year_data, x="Period", y="log_adjusted_fatalities", order=period_order,
               hue="Period", hue_order=period_order, palette=period_palette,
               dodge=False, legend=False, inner="quartile", cut=0, linewidth=1.0, ax=ax)
for violin_body in ax.collections:
    if isinstance(violin_body, PolyCollection):
        violin_body.set_alpha(0.36)
sns.stripplot(data=year_data, x="Period", y="log_adjusted_fatalities", order=period_order,
              hue="Period", hue_order=period_order, palette=period_palette, dodge=False,
              alpha=0.48, size=2.3, jitter=0.14, legend=False, ax=ax)
period_log_means = year_data.groupby("Period")["log_adjusted_fatalities"].mean().reindex(period_order)
ax.scatter([0, 1], period_log_means.values, marker="o", s=62, facecolor="white",
           edgecolor=INK, linewidth=1.0, zorder=5)
legend_handles = [Patch(facecolor=period_palette[p], label=p) for p in period_order]
legend_handles.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
                             markeredgecolor=INK, label="Mean"))
ax.legend(handles=legend_handles, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
fig.suptitle("Fatality estimates by period", x=0.09, y=0.99, ha="left", fontsize=17, fontweight="bold")
fig.text(0.09, 0.90, "Quartiles shown; white circles mark means; translucent points are campaign-years",
         ha="left", color=MUTED, fontsize=9)
ax.set_xlabel("")
ax.set_ylabel("log(1 + Peak Fatality Estimate)")
ax.grid(axis="x", visible=False)
fig.subplots_adjust(left=0.12, right=0.75, bottom=0.14, top=0.82)
fig.savefig(OUTPUT_DIR / "02_year_violin.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

# Build one campaign-level mean fatality outcome and modal valid category per ID.
campaign_data = df.dropna(subset=["id", "fatalities_high"]).groupby("id", as_index=False).agg(
    fatalities_high=("fatalities_high", "mean")
)
category_specs = {
    "flank_response": {
        "title": "Fatality estimates by flank response", "short_title": "Flank response",
        "labels": {0: "No violent flank", 1: "Nonviolent discipline", 2: "Toleration of violent flank", 3: "Internal disagreement"}
    },
    "violent_flank": {
        "title": "Fatality estimates by violent-flank status", "short_title": "Violent-flank status",
        "labels": {0: "Primarily violent campaign", 1: "No violent flank", 2: "Violent flank"}
    },
    "camp_size": {
        "title": "Fatality estimates by campaign size", "short_title": "Campaign size",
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
    ax.set_ylabel("log(1 + campaign-average Peak Fatality Estimate)")
    ax.tick_params(axis="x", labelsize=8, rotation=12 if len(plot_order) >= 4 else 0)
    ax.grid(axis="x", visible=False)
    fig.subplots_adjust(left=0.10, right=0.71, bottom=0.20, top=0.82)
    fig.savefig(OUTPUT_DIR / f"03_{column}_violin.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
    plt.show()
    plt.close(fig)

# %% [markdown]
# ## 4. Pairwise comparisons
#
# **Requested prompt:** Group by campaign ID and compare every pair of flank-response, violent-flank, and campaign-size subgroups. Provide the first-group mean, difference in means, standard error of the difference, two-tailed p-value, and Bonferroni-adjusted p-value. Save the table as an image. Create one paired violin image and one confidence-interval image per subgroup pair.
#
# **Code explanation:** Two-sided Welch tests compare raw campaign-average fatalities. Bonferroni adjustment is applied within each factor family. Each pair gets an individual violin figure on the log-adjusted scale, with quartiles, a white-circle mean, and translucent jittered campaign points. Each confidence-interval figure contains exactly two rows, one for each subgroup, with the raw campaign-average mean and a 95% t interval. The table and all figures are displayed and saved to the versioned output folder.
#
# **Assumptions:** One campaign ID contributes its average observed fatalities_high and modal valid group code; ties in modal codes use the lowest code. Welch tests treat campaign-level observations as independent and allow unequal variances. Pairwise comparisons are two-sided; Bonferroni correction is within each factor family. The CI images show separate t-based confidence intervals for the two subgroup means, not a confidence interval for their difference. The x-axis uses thousands of fatalities to keep estimates legible.
#
# %%
pairwise_rows = []
for column, spec in category_specs.items():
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
            mean_difference = values_a.mean() - values_b.mean()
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
                "Difference in means (first − second)": mean_difference,
                "Standard error of difference": standard_error_difference,
                "Two-tailed p-value": pair_test.pvalue
            })
    number_of_family_tests = len(family_rows)
    for row in family_rows:
        row["Bonferroni-adjusted p-value"] = min(row["Two-tailed p-value"] * number_of_family_tests, 1.0)
        pairwise_rows.append(row)

pairwise_table = pd.DataFrame(pairwise_rows)
pairwise_display = pairwise_table.drop(columns=["Factor", "Code first", "Code second"])
print("Pairwise Welch tests; Bonferroni adjustment is within each grouping family.")
display(pairwise_display.round(6))

table_rows = []
for _, row in pairwise_display.iterrows():
    table_rows.append([
        row["Comparison"],
        f"{row['Mean fatalities (first group)']:,.1f}",
        f"{row['Difference in means (first − second)']:,.1f}",
        f"{row['Standard error of difference']:,.1f}",
        f"{row['Two-tailed p-value']:.4g}",
        f"{row['Bonferroni-adjusted p-value']:.4g}"
    ])
fig, ax = plt.subplots(figsize=(18, 9.5))
ax.axis("off")
fig.suptitle("Pairwise comparisons of campaign fatality estimates", x=0.04, y=0.985,
             ha="left", fontsize=17, fontweight="bold")
fig.text(0.04, 0.92, "Two-sided Welch tests; Bonferroni adjusted within factor; outcome is campaign-average fatalities_high",
         ha="left", color=MUTED, fontsize=9)
table = ax.table(cellText=table_rows,
                 colLabels=["Comparison", "First-group mean", "Mean difference", "SE of difference",
                            "Two-tailed p", "Bonferroni-adjusted p"],
                 colWidths=[0.31, 0.14, 0.14, 0.14, 0.12, 0.15],
                 cellLoc="left", loc="center")
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.28)
for (row_index, column_index), cell in table.get_celld().items():
    cell.set_edgecolor(GRID)
    if row_index == 0:
        cell.set_facecolor(RUST)
        cell.set_text_props(color="white", weight="bold")
    elif row_index % 2 == 0:
        cell.set_facecolor("#F1E8E2")
        cell.set_text_props(color=INK)
    else:
        cell.set_facecolor(PAPER)
        cell.set_text_props(color=INK)
fig.subplots_adjust(left=0.03, right=0.98, top=0.87, bottom=0.04)
fig.savefig(OUTPUT_DIR / "04_pairwise_comparisons.png", dpi=180, bbox_inches="tight", facecolor=PAPER)
plt.show()
plt.close(fig)

# One violin plot image for every subgroup pair.
for column, spec in category_specs.items():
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
        means = pair_data.groupby("Category")["log_adjusted_fatalities"].mean().reindex(pair_order)
        ax.scatter([0, 1], means.values, marker="o", s=58, facecolor="white",
                   edgecolor=INK, linewidth=0.9, zorder=5)
        violin_legend = [Patch(facecolor=pair_palette[label], label=label) for label in pair_order]
        violin_legend.append(Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
                                    markeredgecolor=INK, label="Mean"))
        ax.legend(handles=violin_legend, frameon=False, loc="center left",
                  bbox_to_anchor=(1.02, 0.5), fontsize=8)
        fig.suptitle(f"{label_a} vs {label_b}", x=0.09, y=0.99, ha="left", fontsize=16, fontweight="bold")
        fig.text(0.09, 0.90, f"{spec['short_title']}; log-adjusted campaign means; quartiles, mean, and individual campaigns",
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

# One confidence-interval number line image for every subgroup pair; only the two compared groups appear.
for column, spec in category_specs.items():
    family_plot = pairwise_table.loc[pairwise_table["Factor"] == column].copy()
    group_codes = sorted(campaign_data[column].dropna().astype(int).unique())
    factor_palette = {spec["labels"].get(code, str(code)): PALETTE[index % len(PALETTE)]
                      for index, code in enumerate(group_codes)}
    for _, row in family_plot.iterrows():
        codes = [int(row["Code first"]), int(row["Code second"])]
        labels = [spec["labels"].get(code, str(code)) for code in codes]
        values_by_code = [campaign_data.loc[campaign_data[column] == code, "fatalities_high"] for code in codes]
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
        fig, ax = plt.subplots(figsize=(8.0, 2.8))
        y_positions = [0.25, 0.75]
        for index, label in enumerate(labels):
            mean_thousands = means[index] / 1000
            lower_thousands = lowers[index] / 1000
            upper_thousands = uppers[index] / 1000
            ax.errorbar(mean_thousands, y_positions[index],
                        xerr=[[mean_thousands - lower_thousands], [upper_thousands - mean_thousands]],
                        fmt="o", color=factor_palette[label], ecolor=factor_palette[label],
                        capsize=4, markersize=6, linewidth=1.5)
        ax.set_yticks(y_positions)
        ax.set_yticklabels(labels, fontsize=8)
        ax.set_ylim(0.05, 0.95)
        ax.set_xlabel("Mean campaign fatalities_high (thousands), with 95% t confidence interval")
        ax.set_ylabel("")
        ci_legend = [Line2D([0], [0], marker="o", color=factor_palette[label], linestyle="", label=label)
                     for label in labels]
        ax.legend(handles=ci_legend, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
        ax.grid(axis="y", visible=False)
        fig.suptitle(f"Mean fatalities: {labels[0]} vs {labels[1]}", x=0.09, y=0.99,
                     ha="left", fontsize=14, fontweight="bold")
        fig.text(0.09, 0.86, f"{spec['short_title']}; each row is one subgroup mean and its CI",
                 ha="left", color=MUTED, fontsize=8)
        fig.subplots_adjust(left=0.25, right=0.72, bottom=0.22, top=0.76)
        fig.savefig(OUTPUT_DIR / f"06_pairwise_ci_{column}_{codes[0]}_vs_{codes[1]}.png",
                    dpi=180, bbox_inches="tight", facecolor=PAPER)
        plt.show()
        plt.close(fig)
