# Full analysis with summed campaign fatalities

This analysis complements the duration-by-summed-fatalities comparison in `Duration_Analysis.ipynb`. It repeats the previous year and grouping analyses using campaign-level sums of annual `fatalities_high`.

## Aggregation and flags

The workbook contains 2,717 campaign-year records across 384 campaign IDs. Thirty-five IDs have no nonmissing fatalities estimate; 349 campaigns contribute to fatality analyses. Annual `fatalities_high` observations are summed within each campaign ID. Year period is assigned from the maximum observed year; start/end span uses minimum/maximum observed year. Flank response, violent-flank status, and campaign size use the modal valid code within ID; ties select the lowest code. This can hide changes within a campaign. The sum assumes annual estimates are distinct, non-overlapping amounts; if records overlap or are cumulative, fatalities can be double-counted.

## Analysis by campaign end year

There are 188 campaigns ending by 1994 and 161 ending after 1994. Mean summed fatalities are 34,997.968 and 5,006.311, respectively; earlier minus later is 29,991.658. A two-tailed Welch test gives t=1.6902, df=188.33, p=0.092652. At α=0.05, fail to reject equal means. This does not prove the means are equal. The test uses raw campaign sums; year figures display `log1p` sums.

## Pairwise comparisons

The table contains six flank-response pairs, three violent-flank pairs, and one binned-size pair (10 total). The Bonferroni family sizes are m=6, m=3, and m=1, respectively. Two raw p-values are below .05, both in violent-flank status: primarily violent campaign vs. no violent flank (p=0.0303; adjusted p=0.0910), and primarily violent campaign vs. violent flank (p=0.0300; adjusted p=0.0899). None remain significant after adjustment. The binned campaign-size test has p=0.1531.

The six original campaign-size categories are retained in the descriptive violin plot; pairwise testing uses only `<10,000` vs. `10,000 or greater`.

## Interpretation

Welch's t-test compares arithmetic means while allowing unequal variances. Pairwise confidence-interval plots show separate group-mean intervals, not intervals for the mean differences. Fatality sums are highly skewed, so a small number of campaigns can strongly influence means and intervals. Campaign end year is a proxy based on annual observations, not an official end date.
