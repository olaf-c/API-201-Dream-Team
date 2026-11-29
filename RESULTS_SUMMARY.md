# Results summary

## Data and aggregation

The analysis uses 2,717 annual campaign records across 384 campaign IDs. It replaces `-99` with missing values. One campaign contributes one analysis row: `fatalities_high` is the mean of its nonmissing annual estimates, and each grouping variable is represented by its modal nonmissing annual code. If a campaign has tied modal codes, the smallest code wins. The campaign end year is the maximum observed year for that ID, and start year is the minimum. This is a proxy based on annual observations, not an official campaign end date.

The fatality estimate is annual, so averaging it across a campaign describes its average observed annual estimate; it does not estimate cumulative campaign fatalities. Category modes can hide changes in a campaign's response, violence, or size over time. Missing outcomes and missing category codes are excluded from the applicable analysis. Although the workbook has 384 campaign IDs, 35 have no nonmissing `fatalities_high` value and are excluded from campaign-level fatality analyses, leaving 349 campaigns.

## Campaign-size subgroup counts

Counts are campaign IDs, not campaign-year rows. Counts use each ID's modal valid `camp_size` code.

| Campaign-size category | Campaigns |
|---|---:|
| 1–999 | 27 |
| 1,000–9,999 | 114 |
| 10,000–99,999 | 130 |
| 100,000–499,999 | 47 |
| 500,000–1 million | 7 |
| At least 1 million | 17 |
| Missing size | 7 |
| **Campaigns represented in the fatality analysis** | **349** |

The two requested binned categories are 141 campaigns below 10,000 and 201 campaigns at least 10,000 (342 with a usable modal size code). Codes 0 and 1 are treated as below 10,000; codes 2 through 5 are treated as 10,000 or greater.

## Analysis by campaign end year

There are 188 campaigns ending in 1994 or before and 161 ending after 1994. The mean campaign-average `fatalities_high` is 22,084.606 for the earlier group and 649.627 for the later group. The mean difference (earlier minus later) is 21,434.979.

A two-tailed Welch t-test gives t = 1.335, df = 187.03, p = 0.1835. At alpha = 0.05, we fail to reject the null hypothesis that the two population means are equal. This does not prove the means are the same; the observed estimates are noisy and highly skewed. A few large values affect raw means and Welch’s standard error. The test treats independent campaigns, rather than annual rows, as observations and permits unequal group variances.

Both period-chart subtitles include the Welch result. The period violin and mean/CI chart use `log1p` campaign means for visualization; each violin-plot point is one campaign mean, not a campaign-year record. The inferential test above uses raw campaign means, as specified. The plotted log-scale means therefore do not numerically match the raw means in the test.

## Pairwise comparisons

The table contains 10 two-sided Welch comparisons: 6 flank-response pairs, 3 violent-flank pairs, and 1 comparison between the two binned campaign-size groups. The six original campaign-size categories remain in the descriptive violin plot, but are not included in pairwise tests. For each pair, the standard error is the square root of the sum of each group's sample variance divided by its sample size. Bonferroni-adjusted p-values are capped at 1 and adjusted within each factor family: m=6 for flank response, m=3 for violent-flank status, and m=1 for binned campaign size. The adjusted-p column header includes α/m; the code output prints each family size separately. The notebook explains the family sizes and the alternative of treating all 10 comparisons as one family (m=10).

One unadjusted p-value is below 0.05: no violent flank vs violent flank (p = 0.0397), with Bonferroni-adjusted p = 0.1190. No comparison remains below 0.05 after adjustment. The binned campaign-size comparison is not statistically significant (p = 0.2436). These results do not establish that categories cause fatality differences; category comparisons may reflect other campaign characteristics, and the binned-size means remain sensitive to the highly skewed outcome.

The separate pairwise CI charts plot a 95% t interval for each subgroup's mean; they are not confidence intervals for the mean difference. Overlapping or non-overlapping individual intervals are not a substitute for the pairwise Welch test. The pairwise violin plots show the campaign-level log1p distributions, quartiles, white mean points, and jittered campaigns.

## Statistical interpretation and flags

Welch's t-test compares two group means while allowing each group to have a different variance. The p-value measures how unusual a difference at least this large would be if the null hypothesis of equal means were true, under the test's assumptions. It is not the probability that the null hypothesis is true.

The pairwise Welch tests use the same logic for each pair. Bonferroni adjustment multiplies each raw p-value by the number of comparisons in its factor family, limiting the chance of false positives across that family at the cost of lower power. Raw p-value italics and adjusted-significance bolding are descriptive formatting only; no pairwise comparison is bold at alpha 0.05.

Key flags: campaign-year rows are not independent, so aggregation avoids treating repeated years within a campaign as separate independent campaigns; however, the campaign-level independence assumption may still be imperfect. Campaign average outcomes discard variation over a campaign's lifetime. The outcome is severely right-skewed, while the requested inference compares raw means. In addition, treating the maximum observed year as campaign end and the modal category as the campaign-level exposure are practical data rules rather than guaranteed substantive definitions.
