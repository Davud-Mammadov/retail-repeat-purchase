-- Materialize once for all questions in this session.
SELECT * INTO #entry FROM rpt.Entry;
IF (SELECT COUNT(*) FROM #entry) <> (SELECT COUNT(*) FROM rpt.Customer)
    THROW 51001, 'Missing customer activity', 1;
IF EXISTS (SELECT 1 FROM rpt.Invoice i WHERE NOT EXISTS
    (SELECT 1 FROM rpt.Item t WHERE t.invoice_no = i.invoice_no))
    THROW 51002, 'Empty invoice', 1;

-- export: coverage
-- Q1. How many customers have enough follow-up? How often are first visits split?
SELECT COUNT(*) AS customers, SUM(eligible) AS eligible,
       SUM(CASE WHEN invoices > 1 THEN 1 ELSE 0 END) AS split_first,
       MIN(first_day) AS earliest, MAX(first_day) AS latest_entry,
       (SELECT MAX(purchase_date) FROM rpt.Invoice) AS observed_through
FROM #entry;

-- export: duplicates
-- Q10. How sensitive is later value to collapsing identical invoice items?
WITH repeated AS (
    SELECT i.invoice_no, t.sku, t.units, t.price, COUNT(*) AS copies
    FROM #entry e JOIN rpt.Invoice i ON e.customer_id = i.customer_id
    JOIN rpt.Item t ON t.invoice_no = i.invoice_no
    WHERE e.eligible = 1 AND DATEDIFF(day, e.first_day, i.purchase_date) BETWEEN 1 AND 90
    GROUP BY i.invoice_no, t.sku, t.units, t.price
)
SELECT SUM(copies - 1) AS excess_rows, SUM(units * price) AS collapsed_gbp,
       SUM(units * price * copies) AS original_gbp FROM repeated;

-- export: timing
-- Q2. How much repeat activity has accumulated at each checkpoint?
SELECT d.days, COUNT(*) AS eligible, COUNT(CASE WHEN gap_days <= d.days THEN 1 END) AS buyers,
       CAST(100.0 * COUNT(CASE WHEN gap_days <= d.days THEN 1 END) / COUNT(*) AS decimal(6,2)) AS pct
FROM #entry CROSS JOIN (VALUES (7),(14),(30),(45),(60),(75),(90)) d(days)
WHERE eligible = 1 GROUP BY d.days ORDER BY d.days;

-- export: cohorts
-- Q3. How does the 90-day rate move between entry months?
WITH monthly AS (
    SELECT cohort, COUNT(*) AS customers, COUNT(CASE WHEN gap_days <= 90 THEN 1 END) AS buyers
    FROM #entry WHERE eligible = 1 GROUP BY cohort
), rates AS (
    SELECT *, CAST(100.0 * buyers / customers AS decimal(6,2)) AS pct FROM monthly
)
SELECT *, pct - LAG(pct) OVER (ORDER BY cohort) AS change_pp FROM rates ORDER BY cohort;

-- export: segments
-- Q4. Which first-day assortment has the highest rate?
-- Q5. Which has the largest addressable group still inactive on day 30?
WITH groups_by_size AS (
    SELECT band, COUNT(*) AS customers,
           COUNT(CASE WHEN gap_days <= 90 THEN 1 END) AS buyers,
           COUNT(CASE WHEN gap_days > 30 OR gap_days IS NULL THEN 1 END) AS inactive30,
           COUNT(CASE WHEN gap_days BETWEEN 31 AND 90 THEN 1 END) AS later_buyers
    FROM #entry WHERE eligible = 1 GROUP BY band
)
SELECT *, CAST(100.0 * buyers / customers AS decimal(6,2)) AS pct,
       CAST(100.0 * later_buyers / NULLIF(inactive30,0) AS decimal(6,2)) AS later_pct,
       DENSE_RANK() OVER (ORDER BY inactive30 DESC) AS audience_rank
FROM groups_by_size ORDER BY band;

-- export: sensitivity
-- Q6. Does the pattern hold after excluding the opening month and partial September?
SELECT band, COUNT(*) AS customers, COUNT(CASE WHEN gap_days <= 90 THEN 1 END) AS buyers,
       CAST(100.0 * COUNT(CASE WHEN gap_days <= 90 THEN 1 END) / COUNT(*) AS decimal(6,2)) AS pct
FROM #entry WHERE eligible = 1 AND first_day >= '20110101' AND first_day < '20110901'
GROUP BY band ORDER BY band;

-- export: followup
-- Q7. How many repeaters buy on more than one later day?
-- Q8. How concentrated is recorded follow-up value among the highest spenders?
WITH spending AS (
    SELECT e.customer_id, COUNT(*) AS repeat_days, SUM(v.gross_gbp) AS gross
    FROM #entry e JOIN rpt.Visit v ON e.customer_id = v.customer_id
        AND v.purchase_date > e.first_day AND v.purchase_date <= DATEADD(day,90,e.first_day)
    WHERE e.eligible = 1 GROUP BY e.customer_id
), ranked AS (
    SELECT *, NTILE(10) OVER (ORDER BY gross DESC, customer_id) AS bucket FROM spending
)
SELECT COUNT(*) AS buyers, COUNT(CASE WHEN repeat_days >= 2 THEN 1 END) AS multiple_days,
       SUM(gross) AS gross_gbp, COUNT(CASE WHEN bucket = 1 THEN 1 END) AS top_n,
       SUM(CASE WHEN bucket = 1 THEN gross ELSE 0 END) AS top_gbp
FROM ranked;

-- export: bias
-- Q9. What if incomplete histories were treated as fully observed?
SELECT COUNT(*) AS customers, COUNT(CASE WHEN gap_days <= 90 THEN 1 END) AS buyers,
       CAST(100.0 * COUNT(CASE WHEN gap_days <= 90 THEN 1 END) / COUNT(*) AS decimal(6,2)) AS pct
FROM #entry;
