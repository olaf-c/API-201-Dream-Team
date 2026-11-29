# NAVCO fatality analysis: results summary

**Analysis revision:** `1a72e57` (figures are saved under `output_1a72e57/`).  
**Interpretive threshold for the period test:** α = 0.05.

## Prompt summary

The notebook replaces -99 values with missing values and reports annual mean log-adjusted peak fatality estimates by year and final campaign success with 95% bootstrap confidence intervals. It compares 1994 or earlier with post-1994 campaign-year means using a two-tailed Welch t-test and presents log-adjusted estimates with a confidence-interval number line and a violin plot. It then summarizes campaign-level fatality distributions across flank-response, violent-flank, and campaign-size categories. Pairwise comparisons include Welch tests, within-factor Bonferroni adjustment, one violin panel per subgroup pair, a table image, and confidence-interval number lines. No regression or ANOVA is run.

## Data and assumptions

The workbook has 2,717 campaign-year rows across 384 campaign IDs. After cleaning, 907 rows have no fatalities_high value. Each analysis excludes records missing fields it needs.

The annual descriptive chart calculates means of log1p(fatalities_high) by year and final success (0 = not successful; 1 = successful). Its 95% confidence intervals are bootstrap intervals within each year and success group. The lines connect annual estimates; they are not fitted regressions.

The pre/post-1994 comparison uses raw fatalities_high and treats 1994 as part of the first period; post-1994 starts in 1995. It uses a two-sided Welch t-test at α = 0.05. The test treats campaign-year rows as independent even though campaigns can recur across years.

For group and pairwise comparisons, the analysis averages observed annual fatalities_high within ID, giving each campaign one outcome. Each campaign is assigned its modal valid code for the grouping variable; ties use the lowest code. Pairwise comparisons are two-sided Welch t-tests on campaign-level raw mean fatalities. Bonferroni adjustment is applied separately within each factor family. The violin plots use log1p values for display; the table and tests use the raw scale. Pairwise confidence intervals use the Welch-Satterthwaite degrees of freedom.

## Results by analysis

### Annual estimates by year and final success

The line chart plots the mean of log1p(fatalities_high) by year for campaigns marked successful and not successful, with 95% bootstrap confidence intervals. The chart is descriptive and does not fit a trend or estimate a regression slope. The intervals summarize uncertainty in each annual mean; years with few observations can have wider intervals and more variable means. The chart does not establish a causal relationship.

### Before/through 1994 versus after 1994

| Period | Campaign-year n | Mean raw fatalities |
|---|---:|---:|
| 1994 or before | 937 | 7,406.175 |
| After 1994 | 873 | 510.937 |

The observed mean difference (before minus after) is 6,895.238 fatalities. The two-tailed Welch test of H0: mean(before) − mean(after) = 0 gives *t* = 2.0353, df = 936.53, *p* = 0.0421008. Since p < 0.05, reject the null at the chosen threshold. The sample mean is higher in the earlier period. The number-line chart and violin plot use log-adjusted fatalities, while the hypothesis test compares raw means.

### Welch t-tests, explained for an introductory statistics course

A two-sample t-test asks whether the population averages in two groups differ. The null hypothesis here says that the average fatality estimate is equal before/through 1994 and after 1994. The test compares the observed sample-mean difference with its standard error. A difference that is large relative to expected sampling variation produces a t-statistic farther from zero and typically a smaller p-value.

Welch's version estimates each group's variance separately, so it does not require the groups to have equal variances. It also calculates degrees of freedom to account for those separate variance estimates. A two-tailed p-value counts evidence in either direction. Here, p ≈ 0.042 means that, if the null and test assumptions were true, results this far from equal means would occur about 4.2% of the time. It is not the probability the null is true. The result crosses the 0.05 decision threshold, but the test does not account for repeated campaign-year observations from the same campaign. Fatality values are also highly skewed, making means sensitive to unusually large estimates.

### Campaign-level distributions and pairwise comparisons

The notebook shows one overall violin plot for each grouping factor: flank response, violent-flank status, and campaign size. The pairwise section produces 24 comparisons: six flank-response pairs, three violent-flank pairs, and 15 campaign-size pairs. Each pair has its own panel in its factor's pairwise violin figure. The table reports the first group's raw mean, the raw mean difference (first minus second), a two-tailed Welch p-value, its Bonferroni-adjusted value, and the 95% Welch confidence interval for the difference.

No pairwise comparison has an adjusted p-value below 0.05. After accounting for the number of comparisons within each factor, the data do not give sufficient evidence to conclude that a specific pair of campaign-category means differs. This does not prove the means are equal. For the violent-flank contrast code 1 (no violent flank) versus code 2 (violent flank), the unadjusted p-value is 0.0397 and the adjusted p-value is 0.1190; it does not meet the 0.05 threshold after adjustment.

### Reading the confidence-interval number lines

Each number line places a pair on the y-axis and its raw-scale mean difference on the x-axis. Dots show first group minus second group; horizontal bars are 95% Welch intervals. The campaign-size chart scales the x-axis in thousands of fatalities to keep tick labels legible. The zero line represents no estimated mean difference. Intervals crossing zero are compatible with no difference at the 95% level under the test assumptions. These intervals are not causal effects.

## Interpretation limits

These are observational analyses. Campaign-level aggregation makes each ID one unit in the group comparisons, but campaign averages remain skewed and category counts differ. The period test uses repeated campaign-year rows, so dependence within campaigns may make its uncertainty too small. Log adjustment is for plots only; mean comparisons and pairwise tests use raw fatalities. Read the plots alongside sample sizes, confidence intervals, and the grouping rules above.
