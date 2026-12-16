# Data dictionary

The source has one sheet of invoice lines. The three relations below are derived. The customer table is a key registry for integrity checks. Country belongs to the transaction because assigning one permanent market to a customer requires an extra assumption.

| Table | Field | Source or rule |
|---|---|---|
| Customer | customer_id | Integer CustomerID, primary key. Missing IDs cannot be linked. |
| Invoice | invoice_no | InvoiceNo as text, primary key. |
| Invoice | customer_id | Foreign key to Customer. |
| Invoice | purchase_date | Calendar date of InvoiceDate, source clock, no timezone conversion. |
| Invoice | country | Country as reported. |
| Item | row_no | Original worksheet row including header offset. Primary key within this release. |
| Item | invoice_no | Foreign key to Invoice. |
| Item | sku | Trimmed uppercase StockCode matching five digits and optional letters. A merchandise proxy that may omit valid codes. |
| Item | units | Positive integer Quantity. |
| Item | price | Positive UnitPrice in GBP per unit, four decimal places. |
| Visit | customer_id, purchase_date | One row per buyer and active date. |
| Visit | breadth, invoices | Distinct SKUs and invoice numbers that day. |
| Visit | gross_gbp | Sum of units × price. No cancellation matching or cost adjustment. |
| Entry | customer_id, first_day, cohort | First active date per ID and first of its calendar month. |
| Entry | breadth, invoices, band | First-day counts and descriptive SKU bins 1–5, 6–15, 16–30, 31+. |
| Entry | gap_days | Days to next active date. NULL when none observed. |
| Entry | eligible | 1 if first_day + 90 days falls on or before the last qualifying date. |

Description is used only in the initial duplicate diagnostic. Different descriptions can refer to the same SKU. Diagnostic duplicates compare all eight fields after code normalization.

## Export conventions

- **coverage** counts all linked buyers, those eligible and those with multiple first-day invoices across all histories.
- **timing** counts customers reaching a second day by each inclusive checkpoint. The denominator stays fixed.
- **cohorts**, **segments** and **sensitivity** use eligible customers within each group. Change in percentage points uses displayed monthly rates.
- **inactive30** includes customers without any observed second day by day 30. **later_pct** divides first repeats on days 31–90 by this group. Audience rank starts with the largest group.
- **followup** sums all qualifying later days through day 90. The highest decile uses NTILE with customer ID as a deterministic tie-breaker.
- **bias** includes everyone, even if observation ended early. This deliberately changes the population.
- **quality** reports sequential exclusions. Duplicate counts are overlapping diagnostics.
