import pandas as pd
import sqlite3, locale
from pathlib import Path
locale.setlocale(locale.LC_TIME, 'C')
for folder in ['data','reports','sql','dashboard']:
    Path(folder).mkdir(exist_ok=True)
d = pd.read_csv('SCMS_Delivery_History_Dataset.csv')
x = d[['ID','ASN/DN #','Vendor','Country','Scheduled Delivery Date',
       'Delivered to Client Date','Line Item Value']].copy()
x.columns = ['id','shipment','vendor','country','due','actual','usd']
assert x.id.is_unique and not x.isna().any().any()
for col in ['due','actual']:
    x[col] = pd.to_datetime(x[col],format='%d-%b-%y')
x['cents'] = (x.pop('usd')*100).round().astype('int64')
g = x.groupby('shipment')
assert g[['vendor','country','actual']].nunique().max().max()==1
a = g.agg(vendor=('vendor','first'),country=('country','first'),
          due=('due','min'),last_due=('due','max'),
          actual=('actual','first'),cents=('cents','sum')).reset_index()
a['days'] = (a.actual-a.due).dt.days.where(a.due==a.last_due)
assert len(a)==7030 and a.days.isna().sum()==10
assert a.cents.sum()==162758445729
q = """
SELECT vendor, count(days) assessed, sum(days>0) late,
sum(days>14) severe, round(sum(cents)/100.0,2) value_usd,
round(100.0*sum(days<=0)/count(days),2) on_time_pct
FROM deliveries WHERE vendor <> 'SCMS from RDC'
GROUP BY vendor ORDER BY late DESC, vendor
"""
Path('sql/scorecard.sql').write_text(q)
db = sqlite3.connect('data/vendorlab.db')
a.to_sql('deliveries',db,index=False,if_exists='replace')
s = pd.read_sql_query(q,db)
db.close()
assert (s.assessed.sum(),s.late.sum())==(3580,242)
s.to_csv('reports/vendors.csv',index=False,encoding='utf-8-sig')
a[a.days.isna()].to_csv('reports/conflicts.csv',index=False)
print(s.head(3).to_string(index=False))
import plotly.express as px
top = s.head(10).copy()
top['1-14 days'] = top.late-top.severe
top['15+ days'] = top.severe
fig = px.bar(top,y='vendor',x=['1-14 days','15+ days'],
 orientation='h',hover_data=['assessed','on_time_pct'],
 color_discrete_sequence=['#147D78','#C45929'],
 title='SCMS | Top 10 vendors by late deliveries, 2006-2015')
fig.update_layout(template='plotly_white',yaxis_autorange='reversed',
 xaxis_title='Late deliveries',yaxis_title='',legend_title='Delay')
fig.write_html('dashboard/delays.html')
