from pathlib import Path
import sqlite3, json, csv
with sqlite3.connect("file:data/vendorlab.db?mode=ro",uri=True) as db:
    rows=db.execute("""SELECT vendor,country,substr(due,1,4),count(*),sum(days>0),sum(days>14),sum(cents)
    FROM deliveries WHERE vendor!='SCMS from RDC' AND days IS NOT NULL GROUP BY 1,2,3""").fetchall()
assert [sum(r[i] for r in rows) for i in (3,4,5)]==[3580,242,115]
with open("reports/models.csv",encoding="utf-8-sig") as f:
    models=list(csv.DictReader(f))
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>VendorLab | Delivery performance</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff3f5;color:#172e43;font:15px/1.5 system-ui;font-variant-numeric:tabular-nums}main{max-width:1220px;margin:auto;padding:26px}header,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header{font-weight:600;margin-bottom:24px}b{color:#007667}article{background:#102e43;color:white;padding:28px;border-radius:18px;border-left:7px solid #56d7b1}article small{color:#8ce7ce}h1{font-size:clamp(26px,4vw,42px);letter-spacing:-.04em;margin:8px 0;line-height:1.15}h2{font-size:18px;margin:0 0 6px}p{margin:6px 0}article p{color:#d8e6ec}small{font-size:12px;letter-spacing:.05em;font-weight:650}select,button{padding:10px;border:1px solid #cfdbdf;background:white;border-radius:8px;color:inherit;max-width:100%;font:inherit}button{cursor:pointer;background:#0d7469;color:white}section{background:white;border:1px solid #dfe6ea;padding:21px;border-radius:15px;min-width:0}.grid,#stats{display:grid;grid-template-columns:repeat(2,1fr);gap:15px;margin:16px 0}#stats{grid-template-columns:repeat(4,1fr)}strong{display:block;font-size:30px;letter-spacing:-.04em}aside,footer{font-size:13px;color:#516779}nav{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}label{max-width:100%}.bar{display:grid;grid-template-columns:37% 1fr 60px;align-items:center;gap:8px;margin:14px 0;font-size:13px}.bar span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.bar i{display:block;height:11px;background:#128477;border-radius:3px}.bar em{font-style:normal;text-align:right;font-weight:600}#trend{display:flex;align-items:end;height:200px;gap:3px}#trend div{flex:1;text-align:center;font-size:11px}#trend i{display:block;margin:6px auto;width:70%;background:#286591;border-radius:4px 4px 0 0}input{width:100%;accent-color:#14766c}table{width:100%;border-collapse:collapse;font-size:14px}td,th{text-align:right;border-bottom:1px solid #e1eaec;padding:10px 5px}td:first-child,th:first-child{text-align:left}a{color:inherit}@media(max-width:780px){main,section{padding:12px}.grid{grid-template-columns:1fr}#stats{grid-template-columns:repeat(2,1fr)}strong{font-size:22px}#trend div{font-size:9px}table{font-size:12px}}
</style>
<main><header><span><b>◩ VendorLab</b> &nbsp; / &nbsp; Procurement analytics</span><span>Rohith Goud Gargula</span></header>
<article><small>SCMS &nbsp; / &nbsp; 2006–2015 &nbsp; / &nbsp; FULL PERIOD</small><h1>Two vendors account for 74% of delays</h1><p>Orgenics had the most late deliveries (91). Aurobindo had the most delays over two weeks (52). Review route and customs records before assigning responsibility.</p></article>
<nav><select id="country" aria-label="Destination"></select><select id="year" aria-label="Scheduled year"></select><button id="reset">Reset filters</button></nav>
<div id="stats"></div><aside>Only external vendor deliveries with consistent due dates. Excludes 3,440 distribution centre deliveries and 10 conflicting schedules. Value covers assessed deliveries only.</aside>
<div class="grid"><section><div class="row"><h2>Vendor risk · top six</h2><select id="limit" aria-label="Minimum volume"><option value="30">30+ deliveries</option><option value="1">All volumes</option></select></div><aside>Points per 100 deliveries · 1 for late, 2 for over 14 days late</aside><div id="risk"></div></section>
<section><h2>Late share by scheduled year</h2><aside>Selected destination across all years · hover for counts</aside><div id="trend"></div></section>
<section><h2>Destinations by late deliveries</h2><aside>Top six for the selected year across all destinations</aside><div id="places"></div></section>
<section><h2>Price negotiation scenario</h2><p><select id="vendor" aria-label="Vendor"></select></p><p id="price"></p><input type="range" min="-15" max="15" value="-5" id="slider" aria-label="Price change percent"><strong id="delta"></strong><p id="budget"></p><aside>Estimated value change for selected deliveries at fixed quantities. Excludes freight and switching costs. No realised savings assumed.</aside></section></div>
<section><h2>Predicting late deliveries · fixed 2014–15 test</h2><aside>2,723 training deliveries · 857 test deliveries · 31 late · independent of dashboard filters</aside>
<table><thead><tr><th>Model</th><th>Brier ↓</th><th>Average precision ↑</th></tr></thead><tbody id="metrics"></tbody></table>
<p>Logistic regression gave the smallest probability errors. Random forest ranked delays best. Validate on another period before using either model for operational decisions.</p></section>
<footer><p><a href="https://www.kaggle.com/datasets/divyeshardeshana/supply-chain-shipment-pricing-data">SCMS Delivery History</a> · Historical USD · Vendor labels as recorded · Late means arrival after scheduled date.</p></footer></main>
<script>
const [data,models]=DATA_HERE,$=id=>document.getElementById(id),sum=(a,k)=>a.reduce((s,r)=>s+r[k],0),money=n=>(n/100).toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0});
function options(id,values,title){let e=$(id),old=e.value;e.replaceChildren(new Option(title,''));for(let v of values)e.add(new Option(v,v));if(values.includes(old))e.value=old}
const distinct=(a,k)=>[...new Set(a.map(r=>r[k]))].sort();
options('country',distinct(data,1),'All destinations');options('year',distinct(data,2),'All years');
function groups(a,k){return distinct(a,k).map(name=>{let g=a.filter(r=>r[k]===name);return {name,n:sum(g,3),late:sum(g,4),bad:sum(g,5)}})}
function bars(id,a,fn){let e=$(id);e.replaceChildren();let top=a.sort((x,y)=>fn(y)-fn(x)).slice(0,6);if(!top.length)e.textContent='No qualifying vendors. Select All volumes or reset filters.';
for(let v of top){let d=document.createElement('div');d.className='bar';d.title=v.name+' | '+v.late+' late of '+v.n+' | '+v.bad+' severe';d.innerHTML='<span></span><i></i><em></em>';d.firstChild.textContent=v.name;d.children[1].style.width=100*fn(v)/(fn(top[0])||1)+'%';d.lastChild.textContent=fn(v).toFixed(id==='risk'?2:0);e.append(d)}}
let current=[];
function price(){let a=current.filter(r=>!$('vendor').value||r[0]===$('vendor').value),v=sum(a,6),p=+$('slider').value;
$('price').textContent='Price change  '+p+'%';$('delta').textContent=a.length?money(v*p/100):'No deliveries';$('budget').textContent=a.length?money(v)+' → '+money(v*(1+p/100)):''}
function update(){let c=$('country').value,y=$('year').value,byC=r=>!c||r[1]===c,byY=r=>!y||r[2]===y;
current=data.filter(byC).filter(byY);let n=sum(current,3),l=sum(current,4);
$('stats').innerHTML=[['DELIVERIES',n.toLocaleString('en-US')],['ON TIME',n?((1-l/n)*100).toFixed(2)+'%':'—'],['LATE',l],['OVER 14 DAYS LATE',sum(current,5)]].map(([k,v])=>'<section><small>'+k+'</small><strong>'+v+'</strong></section>').join('');
bars('risk',groups(current,0).filter(v=>v.n>=+$('limit').value),v=>100*(v.late+v.bad)/v.n);
bars('places',groups(data.filter(byY),1),v=>v.late);
let t=groups(data.filter(byC),2),max=Math.max(0.15,...t.map(v=>v.late/v.n));
$('trend').innerHTML=t.map(v=>'<div title="'+v.late+' late of '+v.n+'">'+(100*v.late/v.n).toFixed(1)+'%<i style="height:'+130*v.late/v.n/max+'px"></i>'+v.name+'</div>').join('');
options('vendor',distinct(current,0),'All selected vendors');price()}
for(let id of ['country','year','limit'])$(id).onchange=update;
$('vendor').onchange=$('slider').oninput=price;
$('reset').onclick=()=>{for(let id of ['country','year','limit','vendor'])$(id).selectedIndex=0;$('slider').value=-5;update()};
const names=['Historical baseline','Logistic regression','Random forest'];
$('metrics').innerHTML=models.map((m,i)=>'<tr><td>'+names[i]+'</td><td>'+Number(m.Brier).toFixed(5)+'</td><td>'+(100*m.Average_precision).toFixed(2)+'%</td></tr>').join('');
update()</script></html>"""
Path('dashboard/executive.html').write_text(html.replace('DATA_HERE',json.dumps([rows,models]).replace('<','\\u003c')),encoding='utf8')
