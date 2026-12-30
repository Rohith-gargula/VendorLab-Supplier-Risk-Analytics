import os,runpy,hashlib,urllib.request,zipfile,io
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
p=Path("SCMS_Delivery_History_Dataset.csv")
if not p.exists():
    with urllib.request.urlopen("https://www.kaggle.com/api/v1/datasets/download/divyeshardeshana/supply-chain-shipment-pricing-data",timeout=90) as f:
        data=zipfile.ZipFile(io.BytesIO(f.read())).read(p.name)
else: data=p.read_bytes()
if hashlib.sha256(data).hexdigest()!="918b992dd3e8d4b64d2a727b2c4ea607603d0c58f19484e73f7b78528c6a8673":
    raise ValueError("Check dataset version before continuing")
if not p.exists(): p.write_bytes(data)
for i in [2,3,5,6]:runpy.run_path(f"phase{i}.py")
