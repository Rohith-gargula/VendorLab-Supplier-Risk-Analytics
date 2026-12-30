"""Publish only the VendorLab PBIP definitions. Run from Windows with Python 3.11."""
from pathlib import Path
import subprocess as sp, tempfile, json, re, sys
repo = "Rohith-gargula/VendorLab-Supplier-Risk-Analytics"
def run(*args, cwd=None):
    return sp.check_output(args,cwd=cwd,text=True).strip()
def prepare(src,out):
    report=json.loads(src.read_text(encoding="utf-8-sig"))["artifacts"][0]["report"]["path"]
    if not re.fullmatch(r'VendorLab[\w -]*\.Report',report): raise ValueError(report)
    root=src.parent
    model=report[:-7]+".SemanticModel"
    out.mkdir()
    files=[src]
    for folder in (root/report,root/model):
        if not folder.is_dir() or folder.resolve().parent!=root.resolve(): raise ValueError(folder)
        for f in folder.rglob("*"):
            parts=f.relative_to(folder).parts
            if any(p.startswith(".") for p in parts) or not f.is_file(): continue
            if f.suffix.lower() not in {".json",".tmdl",".pbir",".pbism",".bim"}: continue
            if not f.resolve().is_relative_to(folder.resolve()) or f.stat().st_size>5000000: raise ValueError(f)
            files.append(f)
    for f in files:
        dest=out/f.relative_to(root)
        s=f.read_text(encoding="utf-8-sig")
        s=re.sub(r'(?i)\b[a-z]:[\\/][^"\r\n]*?Vendor_Intelligence\.xlsx',lambda m: r'C:\\VendorLab\\Vendor_Intelligence.xlsx' if '\\\\' in m[0] else r'C:\VendorLab\Vendor_Intelligence.xlsx',s)
        if re.search(r'(?i)\b[a-z]:[\\/]|@|password|access.token|api.key|bearer |credential|connectionString\s*["=:]|https?://(?!schemas?\.|developer.microsoft.com|powerbi.microsoft.com)|/users/|/home/|\\\\\\\\',s.replace(r'C:\\VendorLab\\Vendor_Intelligence.xlsx','').replace(r'C:\VendorLab\Vendor_Intelligence.xlsx','')):
            raise ValueError("Check for private data in "+str(f))
        if f.suffix!='.tmdl': json.loads(s)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(s,encoding="utf-8")
    r=out/report
    pages=list(r.rglob("page.json"))
    n=len(pages) if pages else len(json.loads((r/"report.json").read_text())["sections"])
    if n!=4 or not (r/"definition.pbir").exists() or not (out/model/"definition.pbism").exists() or not any(p.name in ('model.bim','model.tmdl') for p in (out/model).rglob('*')): raise ValueError("Incomplete report or model")
    (out/"README.md").write_text("Open VendorLab.pbip in Power BI Desktop. This source export excludes private settings, caches and data. For refresh, place the matching five-sheet Vendor_Intelligence.xlsx workbook in C:/VendorLab/ or change the source in Power Query. See [measure notes](../PowerBI.md).",encoding='utf-8')
    print("Validated four pages and",len(files),"source files.")
def main():
    base=Path.home()/"Downloads/VendorLab/PowerBI"
    src=max(base.glob("Review_*/VendorLab.pbip"),key=lambda p:p.stat().st_mtime,default=None)
    if not src: sys.exit("No Review_*/VendorLab.pbip found. Run Get-ChildItem ~/Downloads/VendorLab -Recurse -Filter *.pbip")
    print("Using",src)
    if run("gh","api","user","--jq",".login").lower()!="rohith-gargula": sys.exit("Check GitHub account")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        d=Path(tmp)/"repo"
        run("gh","repo","clone",repo,str(d),"--","--depth","1")
        prepare(src,d/"PowerBI")
        for name,a,b in [('README.md','[Power BI measures]','[Power BI project](PowerBI/) · [Power BI measures]'),('PowerBI.md','The Desktop report and its local workbook are excluded.','[Desktop source](PowerBI/) is included. The local workbook is excluded.')]:
            f=d/name
            f.write_text(f.read_text(encoding='utf-8').replace(a,b,1),encoding='utf-8')
        def git(*args): return run('git',*args,cwd=d)
        git('add','-f','--','PowerBI','README.md','PowerBI.md')
        git('-c','user.name=Rohith Goud Gargula','-c','user.email=Rohith-gargula@users.noreply.github.com','commit','-m','Publish four-page Power BI project definitions')
        git('-c','credential.helper=','-c','credential.helper=!gh auth git-credential','push','origin','HEAD:main')
        if git('rev-parse','HEAD')!=run('gh','api','repos/'+repo+'/commits/main','--jq','.sha'): sys.exit("Check remote commit before retrying")
        print("Verified https://github.com/"+repo+"/tree/main/PowerBI")
if __name__=="__main__": main()
