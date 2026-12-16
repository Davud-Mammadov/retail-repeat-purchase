-- Dedicated lab only. Reload all three tables in one transaction.
IF DB_NAME() <> 'RetailReturnsLab' THROW 51000, 'Wrong database', 1;
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO
IF OBJECT_ID('rpt.Customer') IS NULL
BEGIN
    CREATE TABLE rpt.Customer (
        customer_id int PRIMARY KEY
    );
    CREATE TABLE rpt.Invoice (
        invoice_no varchar(12) PRIMARY KEY,
        customer_id int NOT NULL REFERENCES rpt.Customer,
        purchase_date date NOT NULL,
        country varchar(64) NOT NULL
    );
    CREATE TABLE rpt.Item (
        row_no int PRIMARY KEY,
        invoice_no varchar(12) NOT NULL REFERENCES rpt.Invoice,
        sku varchar(24) NOT NULL,
        units int NOT NULL CHECK (units > 0),
        price decimal(16,4) NOT NULL CHECK (price > 0)
    );
END;
DELETE FROM rpt.Item;
DELETE FROM rpt.Invoice;
DELETE FROM rpt.Customer;
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID('rpt.Item') AND name = 'IX_Item_invoice')
    CREATE INDEX IX_Item_invoice ON rpt.Item(invoice_no);
GO
-- Combine split invoices before sequencing visits.
CREATE OR ALTER VIEW rpt.Visit AS
SELECT i.customer_id, i.purchase_date, COUNT(DISTINCT t.sku) AS breadth,
       SUM(t.units * t.price) AS gross_gbp, COUNT(DISTINCT i.invoice_no) AS invoices
FROM rpt.Invoice i JOIN rpt.Item t ON i.invoice_no = t.invoice_no
GROUP BY i.customer_id, i.purchase_date;
GO
CREATE OR ALTER VIEW rpt.Entry AS
WITH visits AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY purchase_date) AS seq,
           LEAD(purchase_date) OVER (PARTITION BY customer_id ORDER BY purchase_date) AS next_day,
           MAX(purchase_date) OVER () AS last_day
    FROM rpt.Visit
)
SELECT customer_id, purchase_date AS first_day, breadth, invoices,
       DATEFROMPARTS(YEAR(purchase_date), MONTH(purchase_date), 1) AS cohort,
       DATEDIFF(day, purchase_date, next_day) AS gap_days,
       CASE WHEN DATEADD(day, 90, purchase_date) <= last_day THEN 1 ELSE 0 END AS eligible,
       CASE WHEN breadth <= 5 THEN '01-05' WHEN breadth <= 15 THEN '06-15'
            WHEN breadth <= 30 THEN '16-30' ELSE '31+' END AS band
FROM visits WHERE seq = 1;
