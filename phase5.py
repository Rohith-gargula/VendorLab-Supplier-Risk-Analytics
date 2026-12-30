import sqlite3, pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import brier_score_loss, average_precision_score

db = sqlite3.connect("file:data/vendorlab.db?mode=ro", uri=True)
d = pd.read_sql_query("""
SELECT vendor,country,substr(due,6,2) AS month,
due,actual,days>0 AS late FROM deliveries
WHERE days IS NOT NULL AND vendor!='SCMS from RDC'
ORDER BY shipment""", db)
db.close()
cut = "2014-01-01"
a = d[(d.due < cut) & (d.actual < cut)]
b = d[d.due >= cut]
assert (len(a),len(b),b.late.sum()) == (2723,857,31)
cols = ["vendor","country","month"]
enc = OneHotEncoder(handle_unknown="ignore")
X = enc.fit_transform(a[cols])
Z = enc.transform(b[cols])
rows = []
for m in [DummyClassifier(strategy="prior"), LogisticRegression(max_iter=1000),
          RandomForestClassifier(n_estimators=300,min_samples_leaf=15,random_state=42)]:
    p = m.fit(X,a.late).predict_proba(Z)[:,1]
    rows.append([type(m).__name__, brier_score_loss(b.late,p),
                 average_precision_score(b.late,p)])
r = pd.DataFrame(rows,columns=["Model","Brier","Average_precision"])
print(r.round(5).to_string(index=False))
r.to_csv("reports/models.csv",index=False)
