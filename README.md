# VendorLab | Which delivery delays deserve attention first?

![VendorLab-Supplier-Risk-Analytics project cover](https://raw.githubusercontent.com/Rohith-gargula/Rohith-gargula/main/gallery/vendor-cover.svg)
**Rohith Goud Gargula** · Independent portfolio study · SCMS, 2006–2015

[**Explore the live dashboard**](https://rohith-gargula.github.io/Rohith-gargula/) · [One-page decision brief](Brief.pdf) · [Download offline dashboard](https://github.com/Rohith-gargula/VendorLab-Supplier-Risk-Analytics/raw/refs/heads/main/dashboard/executive.html) · [Power BI project](PowerBI/) · [Power BI measures](PowerBI.md) · [Model results](reports/models.csv)

Orgenics had the most late deliveries (91). Aurobindo had the most deliveries over two weeks late (52). Together they accounted for 33.6% of assessed volume and 73.6% of delays. Start with a review of routes and customs records before changing supplier terms.



## Try a decision
Choose 2014 in the year filter. Of 507 assessed deliveries, 18 were late. Reset, then use a 10% price decrease to see how spend changes at fixed volume. Which would you investigate first, frequent short delays or fewer severe ones? [Share your reasoning](https://github.com/Rohith-gargula/VendorLab-Supplier-Risk-Analytics/issues/new?title=VendorLab%20feedback).


## Dashboard walkthrough

Supplier delay concentration and delivery totals

<details>
<summary>View Supplier delay concentration and delivery totals</summary>

[![Supplier delay concentration and delivery totals](vendor.png)](https://rohith-gargula.github.io/Rohith-gargula/)

</details>

Supplier rankings, delay trends and a hypothetical discount

<details>
<summary>View Supplier rankings, delay trends and a hypothetical discount</summary>

[![Supplier rankings, delay trends and a hypothetical discount](vendor-detail.png)](https://rohith-gargula.github.io/Rohith-gargula/)

</details>

## Explore or reproduce
Open dashboard/executive.html locally in Edge or Chrome. To rebuild from the [SCMS source](https://www.kaggle.com/datasets/divyeshardeshana/supply-chain-shipment-pricing-data), use PowerShell in this folder with Python 3.11 and internet access.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
if ($LASTEXITCODE -eq 0) { Start-Process .\dashboard\executive.html }
~~~

The script verifies the source hash. If Kaggle requires login, download the CSV from the source and place it beside run.py. Check source terms before reuse. Raw records are excluded.

## Audit trail
- phase2.py reconciles 10,324 lines to 7,030 ASN/DN IDs and $1,627,584,457.29 in line value. Ten conflicting schedules retain their spend but have no delay label. Removing 3,440 distribution-centre deliveries leaves 3,580 assessed vendor deliveries. Vendor names retain source spelling. analysis.sql is an alternative SQL illustration using a line-level items table. The executable workflow uses the SQL in phase2.py.
- phase3.py calculates Wilson intervals and points per 100 deliveries. A delay over 14 days counts twice. Rankings require 30 assessed deliveries. Aurobindo ranks first with weights 1, 2 and 3. Route mix and correlated shipments may affect comparisons.
- phase5.py uses vendor, destination and scheduled month. Train on 2,723 deliveries due and completed before 2014. Test on 857 due in 2014–15. Encoders fit on training data only. With just 31 late test cases, validate across more periods before deployment.
- phase6.py generates the offline web dashboard. The companion Power BI Desktop project stays on the author's Windows machine. Its 5% scenario covers all external vendor spend including ambiguous schedules. The web simulator uses assessed deliveries only.

Independent educational work with AI-assisted coding and documentation. No employer endorsement or realised savings claimed.
