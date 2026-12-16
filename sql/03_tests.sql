-- Run after loading. Compare the view with invoice dates independently.
SET NOCOUNT ON;
DECLARE @end date = (SELECT MAX(purchase_date) FROM rpt.Invoice);

WITH first_dates AS (
    SELECT customer_id, MIN(purchase_date) AS d
    FROM rpt.Invoice GROUP BY customer_id
), expected AS (
    SELECT f.customer_id, MIN(DATEDIFF(day, f.d, i.purchase_date)) AS gap_days
    FROM first_dates f LEFT JOIN rpt.Invoice i
      ON i.customer_id = f.customer_id AND i.purchase_date > f.d
    WHERE DATEDIFF(day, f.d, @end) >= 90
    GROUP BY f.customer_id
)
SELECT * INTO #expected FROM expected;
SELECT customer_id, gap_days INTO #actual FROM rpt.Entry WHERE eligible = 1;

IF EXISTS (SELECT * FROM #actual EXCEPT SELECT * FROM #expected)
    OR EXISTS (SELECT * FROM #expected EXCEPT SELECT * FROM #actual)
    THROW 51003, 'Eligibility or second purchase mismatch', 1;

IF (SELECT COUNT(*) FROM #actual) <> 3368
    OR (SELECT COUNT(*) FROM #actual WHERE gap_days BETWEEN 1 AND 90) <> 1523
    THROW 51004, 'Pinned release totals changed', 1;

DROP TABLE #actual, #expected;
PRINT 'PASS: eligible customers and next purchase intervals';
