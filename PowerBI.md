# Power BI Desktop companion
The four report pages cover the executive overview, supplier risk, financial scenarios and model evaluation. These are selected measures from the Windows project. [Desktop source](PowerBI/) is included. The local workbook is excluded.

## Reproduce the delivery metrics
After running `run.py`, use this SQLite query against `data/vendorlab.db` to prepare a delivery table. Import the result as FactDeliveries. For time slicing use the scheduled year. A conflicted schedule uses the earliest due year for spend only.

```sql
SELECT shipment, vendor, country, substr(due,1,4) AS ScheduledYear,
       cents / 100.0 AS Procurement_Value,
       CASE WHEN vendor='SCMS from RDC' THEN 'Distribution Centre'
            ELSE 'External Vendor' END AS Channel,
       CASE WHEN vendor <> 'SCMS from RDC' AND days IS NOT NULL THEN 1 ELSE 0 END AS Valid_Vendor_Delivery,
       CASE WHEN vendor <> 'SCMS from RDC' AND days > 0 THEN 1 ELSE 0 END AS Late_Flag,
       CASE WHEN vendor <> 'SCMS from RDC' AND days > 14 THEN 1 ELSE 0 END AS Severe_Flag
FROM deliveries;
```

Create each measure separately. The score counts each severe delay twice and suppresses small samples after filtering.

```dax
Valid Vendor Deliveries = SUM(FactDeliveries[Valid_Vendor_Delivery])

Late Deliveries = SUM(FactDeliveries[Late_Flag])

Severe Delays = SUM(FactDeliveries[Severe_Flag])

Vendor Risk Score =
IF([Valid Vendor Deliveries] >= 30,
   100 * DIVIDE([Late Deliveries] + [Severe Delays], [Valid Vendor Deliveries]))

External Vendor Spend =
CALCULATE(SUM(FactDeliveries[Procurement_Value]), FactDeliveries[Channel]="External Vendor")

Scenario USD = [External Vendor Spend] * SELECTEDVALUE(Discount[Rate], 5) / 100
```

Before adding Scenario USD, create a disconnected table with `Discount = GENERATESERIES(0,15,1)`. Rename Value to Rate and use a single-select slicer.

## Checks
- All years should return 3,580 assessed, 242 late and 115 severe.
- 2014 should return 18 late out of 507.
- 10% of all external spend rounds to $54.22M. The online report's assessed-only equivalent rounds to $53.87M. Neither figure measures realized savings.
