# CRM decision memo | When should we test a reminder?

**Decision.** Run a controlled reminder test after 30 complete days without another purchase. Measure the outcome through day 90. Historical records alone cannot tell us the incremental effect of a message.

## Evidence

1. **Who can we measure?** Of 4,334 identified buyers with qualifying activity, 3,368 entered by 10 September 2011. The remaining 966 lack a full 90-day horizon. Across the full set, 213 buyers had multiple invoices on their first date. Counting invoice two would misclassify their same-day activity. [Coverage](coverage.csv)
2. **When do people return?** By days 30, 60 and 90, cumulative counts reach 627, 1,168 and 1,523. The hypothesis that most observed 90-day repeats arrive within 30 days fails. There are 896 later repeats, or 58.83% of all repeaters. Of 2,741 buyers still inactive after day 30, 32.69% return by day 90 under historical conditions. Prior marketing exposure is unknown. [Timing](timing.csv)
3. **Is the rate stable across entry months?** December 2010 opens at 57.81% and January falls 10.69 percentage points to 47.12%. May records 33.10% and August 43.79%. The opening month can include many existing customers. September contributes only ten eligible calendar days and 54 buyers. Avoid a trend forecast from this series. [Cohorts](cohorts.csv)
4. **Does first-day assortment distinguish buyers?** Rates rise from 41.25% for 1–5 distinct SKUs to 48.68% for 31+, a 7.43-point spread. The ordering supports the breadth hypothesis descriptively. Wholesale status and purchasing frequency could influence both measures. [Segments](segments.csv)
5. **Where is the largest day-30 audience?** The 6–15 band has 861 inactive buyers and 16–30 has 846. Later repeat rates are 29.27% and 35.70% respectively. Their combined 1,707 buyers give a practical starting population, subject to contact permissions and current volume. Neither rate predicts treatment lift. [Audience ranking](segments.csv)
6. **Does the ordering survive a narrower sample?** January–August entry cohorts show 34.46%, 35.57%, 43.51% and 46.52% in ascending breadth order. Overall, 983 of 2,430 return (40.45%). Excluding the boundary months changes the baseline materially while preserving the ordering. [Sensitivity](sensitivity.csv)
7. **How many buyers return repeatedly?** 689 of 1,523 repeat buyers (45.24%) purchase on at least two later dates. Track a third active date as a secondary measure of repeat depth. [Frequency](followup.csv)
8. **How concentrated is subsequent value?** The highest 153 repeat spenders account for £721,924.91 of £1,384,761.78 (52.13%) in days 1–90. Large buyers can dominate aggregate value. Report buyer conversion alongside gross value per randomized customer and its uncertainty. Ranking uses future data and cannot define targeting at day 30. [Value](followup.csv)
9. **What happens without the eligibility rule?** The pooled count becomes 1,815 of 4,334 (41.88%), 3.34 points below the mature sample. This comparison mixes observation length with changes in customer composition. It does not estimate the eventual rate for recent buyers. [Naive estimate](bias.csv)
10. **Do repeated lines drive the monetary result?** Collapsing identical invoice, SKU, quantity and price combinations removes 576 later rows and reduces gross value by £2,974.28 (0.21%) to £1,381,787.50. Every invoice and active date survives this operation. The buyer rate is unchanged. [Duplicate scenario](duplicates.csv)

## Proposed test

On current data, re-estimate the day-31 audience and historical baseline for each band. Exclude opt-outs and suppress recent purchasers immediately before assignment. Randomize eligible customers within basket band and entry week to usual service or usual service plus one reminder. Keep other campaign rules identical.

Predefine the smallest worthwhile lift with CRM and calculate sample size before launch. Compare the share purchasing on days 31–90 across **all assigned customers** by arm, with a confidence interval for the difference. Monitor unsubscribe and complaint rates. Wait for full follow-up. Expand only if lift justifies the intervention and guardrails hold. This extract has no messaging, consent, acquisition cost or margin records.

[Study design and reproduction](../README.md)
