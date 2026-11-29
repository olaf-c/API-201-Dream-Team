# NAVCO fatality analysis: results summary

**Analysis revision:** `8b2ff07` (figures are stored in `output_8b2ff07/`).  
**Interpretive threshold for the period test:** α = 0.05.

## Prompt summary

The notebook cleans the NAVCO data by replacing -99 sentinels with missing values. It plots log-adjusted peak fatality estimates by year and final campaign success using separate linear regressions with 95% confidence bands. It compares 1994 or earlier with post-1994 campaign-year means, then describes campaign-level fatality distributions across flank-response, violent-flank, and campaign-size categories. Pairwise comparisons include Welch tests, within-factor Bonferroni adjustments, violin plots for each category pair, a table image, and confidence-interval number lines.

## Data and assumptions

The workbook has 2,717 campaign-year rows across 384 campaign IDs. After cleaning, 907 rows have no fatalities_high value. Each analysis excludes records missing the fields it needs.

The over-time regression uses campaign-year rows and log1p(fatalities_high), with separate ordinary least-squares fits by final success (0 = not successful; 1 = successful). The shaded bands are 95% confidence intervals for each fitted mean relationship.

The pre/post-1994 comparison uses raw fatalities_high and treats 1994 as part of the first period; post-1994 starts in 1995. It uses a two-sided Welch t-test at α = 0.05. The test treats campaign-year rows as independent, although campaigns can recur across years.

For group and pairwise comparisons, the analysis averages observed annual fatalities_high within ID, giving each campaign one outcome. Each campaign is assigned its modal valid code for the grouping variable; ties use the lowest code. Pairwise comparisons are two-sided Welch t-tests on campaign-level raw mean fatalities. Bonferroni adjustment is applied separately within each factor family. The violin plots use log1p values for display; the table and tests use the raw scale. Confidence intervals for pairwise differences use the Welch-Satterthwaite degrees of freedom.

## Results by analysis

### Fatality estimates over time

Both fitted lines slope downward on the log-adjusted scale. The estimated annual slopes are -0.0346 for not-successful campaigns (R² = 0.042) and -0.0738 for successful campaigns (R² = 0.113). These descriptive regression fits suggest lower log-adjusted fatality estimates in later years on average, but year alone explains a modest share of the observed variation. The shaded confidence bands show uncertainty around each fitted mean line. The chart does not establish that time caused fatality estimates to change, and repeated campaign-year observations may be dependent.

### Before/through 1994 versus after 1994

| Period | Campaign-year n | Mean raw fatalities |
|---|---:|---:|
| 1994 or before | 937 | 7,406.175 |
| After 1994 | 873 | 510.937 |

The observed mean difference (before minus after) is 6,895.238 fatalities. The two-tailed Welch test of H0: mean(before) − mean(after) = 0 gives *t* = 2.0353, df = 936.53, *p* = 0.0421008. Since p < 0.05, reject the null at the chosen threshold. The sample mean is higher in the earlier period. The number-line chart and violin plot use log-adjusted fatalities, while the hypothesis test compares raw means.

### Welch t-tests, explained for an introductory statistics course

A two-sample t-test asks whether the population averages in two groups differ. The null hypothesis here says that the average fatality estimate is equal before/through 1994 and after 1994. The test compares the observed sample-mean difference with its standard error. A difference that is large relative to expected sampling variation produces a t-statistic farther from zero and typically a smaller p-value.

Welch's version estimates each group's variance separately, so it does not require the groups to have equal variances. It also calculates degrees of freedom to account for those separate variance estimates. A two-tailed p-value counts evidence in either direction. Here, p ≈ 0.042 means that, if the null and test assumptions were true, results this far from equal means would occur about 4.2% of the time. It is not the probability the null is true. The result crosses the 0.05 decision threshold, but the test does not account for repeated campaign-year observations from the same campaign. Fatality values are also highly skewed, making means sensitive to unusually large estimates.

### Campaign-level distributions and pairwise tests

The notebook shows one overall violin plot for each grouping factor: flank response, violent-flank status, and campaign size. The pairwise section produces 24 comparisons: six flank-response pairs, three violent-flank pairs, and 15 campaign-size pairs. Each pair has its own panel in the factor's pairwise violin figure. The pairwise table reports the first group's raw mean, the raw mean difference (first minus second), a two-tailed Welch p-value, and its Bonferroni-adjusted value. It also includes the 95% Welch confidence interval for the difference.

No pairwise comparison has an adjusted p-value below 0.05. After accounting for the number of pairs examined within each factor, the data do not give sufficient evidence to conclude that a specific pair of campaign-category means differs. This does not prove the means are equal. For the focused violent-flank contrast, code 1 (no violent flank) versus code 2 (violent flank), the unadjusted p-value is 0.0397 and the adjusted p-value is 0.1190; it does not meet the 0.05 threshold after adjustment.

### Reading the confidence-interval number lines

Each number line places a category pair on the y-axis and its estimated raw-scale mean difference on the x-axis. Dots are estimates for first group minus second group; horizontal bars are 95% Welch intervals. The x-axis uses thousands of fatalities for campaign-size comparisons to keep tick labels legible. The vertical zero line represents no estimated mean difference. Intervals crossing zero are compatible with no difference at the 95% level under the test assumptions. These intervals are not causal effects.

## Interpretation limits

These are observational analyses. Campaign-level aggregation makes each ID one unit in the group comparisons, but the campaign averages remain skewed and category counts differ. The period test uses repeated campaign-year rows, so dependence within campaigns may make its uncertainty too small. Log adjustment is for plotting only; all mean comparisons and pairwise tests use raw fatalities. Read the plots together with sample sizes, confidence intervals, and the grouping rules above.
