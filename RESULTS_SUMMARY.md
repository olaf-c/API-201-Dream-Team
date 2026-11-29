# NAVCO fatality analysis: results summary

**Analysis revision:** `113acfc` (the current figures are stored under `output_113acfc/`).  
**Interpretive threshold:** α = 0.05.

## Prompt summary

The notebook replaces -99 missing-value codes, groups campaigns by their last observed year to compare campaigns ending in 1994 or earlier with those ending later, and summarizes campaign-level fatality estimates by flank-response, violent-flank, and campaign-size categories. It runs a two-tailed Welch test for the period means, then reports all category-pair Welch comparisons with standard errors and within-factor Bonferroni adjustments. Every subgroup pair has its own violin image and its own confidence-interval image. No regression or ANOVA is run.

## Data and assumptions

The workbook contains 2,717 campaign-year records across 384 campaign IDs. After cleaning, 907 campaign-year rows have missing fatalities_high values. Analysis excludes records missing the fields each analysis requires.

For the year analysis, the campaign end year is the latest observed nonmissing year for that campaign. 1994 is included in the first group. The outcome is each campaign's mean observed fatalities_high across its campaign-year records; a campaign with no observed fatalities_high value is excluded. This yields 188 campaigns ending in 1994 or earlier and 161 ending after 1994.

For group and pairwise comparisons, each campaign is assigned the modal valid category code; ties use the lowest code. Pairwise tests compare campaign-level average fatalities_high on the raw scale with two-sided Welch tests. Bonferroni adjustment is applied separately within each factor family. Plots use log1p(fatalities_high) for shape and display, while mean tables and hypothesis tests use the raw scale. Pairwise confidence-interval images plot a separate 95% t interval for each subgroup mean, not a confidence interval for the difference between the two means.

## Results by analysis

### Campaigns ending in 1994 or earlier versus after 1994

| Campaign end period | Campaign n | Mean campaign-average fatalities |
|---|---:|---:|
| 1994 or before | 188 | 22,084.606 |
| After 1994 | 161 | 649.627 |

The observed mean difference (earlier minus later) is 21,434.979. The two-tailed Welch test of H0: mean(earlier) − mean(later) = 0 gives *t* = 1.3350, df = 187.03, and *p* = 0.183483. Since p > 0.05, fail to reject the null. The earlier group has a larger sample mean, but this test does not provide sufficient evidence at the 0.05 threshold to conclude that the population means differ. The period confidence-interval number line and violin plot show log-adjusted campaign averages; the test compares raw campaign averages.

### Welch t-tests, explained for an introductory statistics course

A two-sample t-test asks whether the population averages in two groups differ. The null hypothesis here says the average campaign fatality estimate is equal for campaigns ending by 1994 and campaigns ending later. The test compares the observed difference between sample means with its standard error. A difference that is large relative to expected sampling variation produces a t-statistic farther from zero and usually a smaller p-value.

Welch's version estimates each group's variance separately, so it does not require the two groups to have equal variances. It also adjusts the degrees of freedom to reflect those separate variance estimates. A two-tailed p-value counts evidence in either direction. Here, p ≈ 0.183 means that, if the null and test assumptions were true, a t-statistic this far from zero or farther would occur about 18.3% of the time. It is not the probability the null is true. Because 0.183 is above 0.05, the analysis fails to reject the null; it does not prove the population means are exactly equal.

### Campaign-level group distributions and pairwise comparisons

The analysis creates overall violin plots for flank response, violent-flank status, and campaign size. It then tests all 24 subgroup pairs: six flank-response pairs, three violent-flank pairs, and 15 campaign-size pairs. The table includes each pair, the first group's raw mean, the raw mean difference (first minus second), its standard error, a two-tailed Welch p-value, and a Bonferroni-adjusted p-value. The table is also saved as a PNG image.

No pairwise comparison has a Bonferroni-adjusted p-value below 0.05. After accounting for the comparisons within each factor, these results do not provide sufficient evidence that any specific pair of category means differs. For code 1 (no violent flank) versus code 2 (violent flank), the unadjusted p-value is 0.0397 and the adjusted p-value is 0.1190, so it does not meet the 0.05 threshold after adjustment.

Each pair has a separate log-adjusted violin plot with quartile lines, a white-circle mean, and translucent jittered campaign points. Each pair also has a separate mean interval plot with exactly two y-axis entries, one for each subgroup. The horizontal dot and interval for each subgroup show its raw campaign-average mean and a 95% t confidence interval. The campaign-size interval x-axes use thousands of fatalities so their labels remain readable.

## Interpretation limits

These are observational summaries and tests, not causal estimates. The campaign-end classification depends on the last year recorded in the workbook. Campaign fatality means can be strongly skewed and category counts differ. Welch's method accommodates unequal variances, but the confidence intervals rely on the stated campaign-level independence assumption. Bonferroni adjustment is conservative and may reduce power. Log adjustment is used only for plots; tests and table means use raw fatalities. No regression or ANOVA is performed.
