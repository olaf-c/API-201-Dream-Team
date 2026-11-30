# Results: campaigns ending after 1994

The source contains 384 campaign IDs. Using latest observed year as the campaign end-year proxy retains 167 campaigns that end after 1994. Of these, 161 have at least one nonmissing `fatalities_high` value and an observed year span, so they contribute to the campaign-average analyses. Their end-year cohorts contain 30 campaigns ending 1995–1999, 54 ending 2000–2009, and 77 ending 2010 or later.

The mean estimate within a campaign is calculated from available annual observations. The graphs show `log(1 + campaign-average fatalities_high)` where noted, while Welch comparisons and confidence intervals use the untransformed arithmetic campaign averages. The year chart reports mean estimates by campaign end year with 95% t intervals.

## Pairwise comparisons

There are 16 two-sided Welch comparisons. Bonferroni adjustment is applied within each factor family: flank response has m=6 comparisons, violent-flank status m=3, binned campaign size m=1, and duration m=6. Two violent-flank comparisons are significant after adjustment: “primarily violent campaign” versus “no violent flank” (raw p≈0.000022; adjusted p≈0.000066) and “primarily violent campaign” versus “violent flank” (raw p≈0.000085; adjusted p≈0.000255). Other comparisons, including duration pairs, do not meet the adjusted 0.05 threshold. These are associations between campaign categories and the average estimate; they do not establish causation.

## Why there is no pre/post-1994 test

All campaigns ending in 1994 or earlier are excluded by design. Therefore, a comparison of campaigns ending before/after the cutoff and its Welch test cannot be estimated from this filtered sample. The notebook instead describes end-year patterns and post-1994 cohorts; it does not imply that these cohorts are a substitute test of the pre/post contrast.

## Interpretation flags

- A campaign ending after 1994 may include observed years before 1995. Its campaign average uses all observed rows for that campaign. Filtering those earlier rows too would define a different estimand.
- The mean is an average annual estimate across observed campaign-year records, not a total campaign fatality count. Campaigns with more recorded years still contribute only one campaign-level observation.
- End year and duration are based on observed years, not official campaign start/end dates. Gaps inside the observed span count toward duration.
- Flank-response, violent-flank, and size codes can vary across years; the modal valid code represents the campaign, with ties resolved to the lower code.
- Welch tests treat campaigns as independent and allow unequal variances. Skew and small subgroups can make means and confidence intervals sensitive to outliers.
