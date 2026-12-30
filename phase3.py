import pandas as pd
import plotly.express as px

s = pd.read_csv("reports/vendors.csv")
assert (s.assessed.sum(), s.late.sum(), s.severe.sum()) == (3580,242,115)
s = s[s.assessed > 0].copy()
n = s.assessed
p = s.late / n
z = 1.96
mid = (p + z*z/(2*n))/(1+z*z/n)
margin = z*((p*(1-p)+z*z/(4*n))/n)**0.5/(1+z*z/n)
s["late_pct"] = 100*p
s["low95"] = 100*(mid-margin).clip(lower=0)
s["high95"] = 100*(mid+margin).clip(upper=1)
s["severe_pct"] = 100*s.severe/n
for w in [1,2,3]:
    s[f"score_{w}"] = 100*(s.late+(w-1)*s.severe)/n
s = s.sort_values("score_2", ascending=False)
s.round(3).to_csv("reports/risk.csv",index=False)
v = s[s.assessed >= 30].copy()
print(v[["vendor","late_pct","low95","high95","score_2"]].head().round(2).to_string(index=False))
fig = px.bar(v, x="score_2", y="vendor", orientation="h",
    hover_data=["assessed","late","severe","low95","high95"],
    title="Delay points per 100 deliveries | 30+ assessed",
    labels={"score_2":"1 point per late delivery, 2 if over 14 days late","vendor":""},
    template="plotly_white", height=780)
fig.update_yaxes(autorange="reversed")
fig.write_html("dashboard/risk.html")
