![The second purchase — UK online retail, 2010–2011](visuals/cover.svg)

# Retail customer retention analysis

**Should a retailer send a reminder after 30 quiet days?** A UK gift retailer’s 541,909 invoice lines reveal that most repeat buyers return after the first month. The analysis identifies whom to include in a test and how long to measure its impact.

`SQL Server 2025` · `T-SQL` · `Python` · `Pandas` · `Matplotlib` · `Git`

[Decision memo](reports/analysis.md) · [SQL queries](sql/02_analysis.sql) · [Data dictionary](docs/dictionary.md) · [Reproduce the analysis](#reproduction-guide)

![From the UCI workbook through Pandas and SQL Server to checked CSVs and SVGs](visuals/pipeline.svg)

![90-day executive dashboard. 1,523 of 3,368 buyers returned. 896 returned after day 30.](visuals/dashboard.svg)

### Executive summary

- **Measure through day 90.** A 30-day scorecard misses 896 of 1,523 repeat buyers. Count purchases on a different calendar day and give each buyer the full observation window.
- **Test a day-31 reminder.** The two largest eligible groups include 1,707 buyers. Randomize within each group to distinguish incremental purchases from the historical pattern.
- **Track buyer conversion first.** Just 153 customers account for 52.13% of gross repeat value. A few large orders could dominate a campaign’s sales total.

## CRM opportunity

![Potential day-31 audience by first-day product count, with observed days 31–90 returns](visuals/audience.svg)

The 6–15 and 16–30 product groups have similar audience sizes (861 and 846). Their subsequent repeat rates differ by 6.43 percentage points. Check current volume and contact permissions before sizing the experiment. [Audience data](reports/segments.csv)

## Business context and questions

The decision scenario is hypothetical. The underlying transactions are real. CRM owns contact timing, merchandising wants to understand basket mix, and analytics owns the measurement design.

The study tests three expectations. Most repeaters return in the first month, broader baskets are associated with more repeats, and the breadth pattern survives removal of boundary months. The first expectation fails. The other two hold descriptively.

| Business question | Evidence |
|---|---|
| 1. Who has a complete observation window? | [Eligibility](reports/coverage.csv) |
| 2. How quickly do buyers return? | [Timing](reports/timing.csv) |
| 3. How does the rate change month to month? | [Cohorts](reports/cohorts.csv) |
| 4. Which basket group returns most often? | [Breadth](reports/segments.csv) |
| 5. Where is the largest day-31 test audience? | [Audience](reports/segments.csv) |
| 6. Does the pattern survive excluding boundary months? | [Sensitivity](reports/sensitivity.csv) |
| 7. How often does a second purchase lead to a third observed day? | [Frequency](reports/followup.csv) |
| 8. How concentrated is follow-up value? | [Spending](reports/followup.csv) |
| 9. How much does the denominator matter? | [Incomplete histories](reports/bias.csv) |
| 10. How sensitive is gross value to duplicate handling? | [Alternative rule](reports/duplicates.csv) |

## Dataset and data model

The workbook covers 1 December 2010 through 9 December 2011. Customers include wholesalers. A UK-based seller serves multiple countries. The analysis retains all markets.

![ER diagram showing Customer to Invoice and Invoice to Item, both one-to-many](visuals/model.svg)

One customer can have multiple invoices on the same date. This happens on the first day for 213 customers. The model preserves invoices for reconciliation and combines them into purchase days for retention. [Field definitions](docs/dictionary.md)

## Data cleaning and Python processing

[Preparation](python/prepare.py) verifies the ZIP digest, reads the worksheet, normalizes product codes and checks that each invoice maps to one customer, date and country. Exclusions are sequential.

![Data cleaning funnel from 541,909 source rows to 396,337 qualifying invoice lines](visuals/cleaning.svg)

Missing IDs account for the largest exclusion, 135,080 lines. Monitor ID capture before using this measure to represent the whole customer base.

The [quality profile](reports/quality.csv) flags 5,187 possible duplicates among retained lines. The workbook lacks a unique invoice-line identifier. Keeping repeated rows preserves possible legitimate purchases. Collapsing identical follow-up items changes gross value by 0.21%.

## SQL analysis

[The loader](python/run.py) inserts 4,334 customers, 18,402 invoices and 396,337 items in one transaction. Foreign keys reject broken links. [Two views](sql/01_model.sql) separate purchase days from customer histories. The key step runs after the day-level aggregation.

```sql
SELECT customer_id, purchase_date,
       LEAD(purchase_date) OVER (
           PARTITION BY customer_id ORDER BY purchase_date
       ) AS next_day
FROM rpt.Visit;
```

[The analysis](sql/02_analysis.sql) uses the first row per customer, retains non-returners in the denominator, compares months with LAG and ranks audiences by size. [Independent tests](sql/03_tests.sql) recalculate eligibility and gaps from invoice dates.

## Exploratory analysis and key findings

### How much does the observation window matter?

![Cumulative repeat rate rises from 5.40% by day 7 to 45.22% by day 90](visuals/timing.svg)

**A 30-day scorecard misses 896 of 1,523 repeat buyers.** Of the 2,741 customers still inactive after day 30, 32.69% purchase by day 90. Use a control group to separate the effect of a reminder from purchases that would have happened anyway. [Checkpoint counts](reports/timing.csv)

Including 966 customers with incomplete follow-up yields 41.88% instead of 45.22%. Keep the 90-day eligibility rule consistent across cohorts.

### Do entry months look alike?

![Ten entry cohorts with a 90-day repeat rate benchmark of 45.22% and a partial September cohort](visuals/cohorts.svg)

The opening cohort returns at 57.81%, compared with 33.10% in May. December may include established buyers. September covers only 54 buyers entering through 10 September. Use full entry months for planning. Restricting entry to January–August gives 40.45% overall. [Cohort data](reports/cohorts.csv)

### Does the first basket help distinguish customers?

![Repeat rates by number of distinct products on the first purchase day](visuals/segments.svg)

The 31+ product group exceeds the 1–5 group by 7.43 percentage points. Rates also increase across the four groups in the [January–August sensitivity check](reports/sensitivity.csv). Use breadth for grouping in the test. The comparison cannot establish that adding products causes repeat purchases.

### How concentrated is repeat value?

![153 buyers make up 10.05% of repeat buyers and account for 52.13% of gross repeat value](visuals/concentration.svg)

Of 1,523 repeat buyers, 689 buy on two or more later dates. Gross merchandise value on days 1–90 totals £1,384,761.78, including £721,924.91 from the top 153. Report gross value per assigned buyer alongside conversion. Future spending cannot identify whom to contact on day 31. [Follow-up data](reports/followup.csv)

## Business recommendations and limitations

Refresh the baseline on current, contactable customers. Randomize a reminder against usual service and compare day-31–90 purchase rates across assigned groups. Monitor complaints and opt-outs. [Read the ten answers and experiment design](reports/analysis.md).

First observed purchase can occur long after acquisition. Anonymous purchases cannot be linked. Product codes approximate merchandise. Gross figures exclude cancellation lines without matching them to sales. Costs, campaign exposure and permissions are unavailable. The data cannot establish profit, campaign impact or a current benchmark.

## Repository structure

| Path | Purpose |
|---|---|
| [data](data/README.md) | Source and local storage |
| [sql](sql/) | Model, business questions and checks |
| [python](python/) | Preparation, loading, export and rendering |
| [visuals](visuals/) | Executive dashboard and supporting SVGs |
| [reports](reports/) | Decision memo and aggregate CSVs |
| [docs](docs/) | Data dictionary and metric definitions |

## Reproduction guide

Tested on Windows with Python 3.13, SQL Server 2025 Developer, ODBC Driver 18, sqlcmd and Windows authentication. Use a dedicated local default instance database. The loader **replaces the contents of the three lab tables** and updates both views on each run. Run from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python python/prepare.py
# Once only, on a server where this database name is unused
sqlcmd -S . -E -C -b -Q "CREATE DATABASE RetailReturnsLab"
python python/run.py
sqlcmd -S . -E -C -b -d RetailReturnsLab -i sql/03_tests.sql
python python/visuals.py
```

Expect 3,368 eligible customers, 1,523 repeaters and a PASS message. For the gallery alone, run [visuals.py](python/visuals.py) against the committed exports. No database connection is needed for that step.

### Optional SQL Server connection

The Python loader defaults to the local instance with Windows authentication. To use another instance, set `RETAIL_ODBC` in your PowerShell session before running the loader. For example, for a local named instance:

```powershell
$env:RETAIL_ODBC = 'DRIVER={ODBC Driver 18 for SQL Server};SERVER=.\SQLEXPRESS;DATABASE=RetailReturnsLab;Trusted_Connection=yes;TrustServerCertificate=yes;'
```

The override accepts a complete ODBC connection string. Keep credentials outside the repository. The SQL safety check still requires the dedicated database name `RetailReturnsLab`. Use the same instance in both `sqlcmd` commands with `-S .\SQLEXPRESS` and adjust authentication as needed. Remove the session override with `Remove-Item Env:RETAIL_ODBC`.

## Data sources and credits

Daqing Chen (2015), [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), UCI Machine Learning Repository, [DOI 10.24432/C5BW33](https://doi.org/10.24432/C5BW33). Source and filtered, grouped derivatives are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code and documentation use the [MIT license](LICENSE).

The published metrics come from executed queries on the cited dataset.
