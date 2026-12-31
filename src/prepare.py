"""Rebuild the shareable datasets from the course files; original inputs stay private."""
from __future__ import annotations
import argparse,csv,collections,json
from pathlib import Path
from decimal import Decimal, ROUND_HALF_EVEN
from contextlib import closing
ROOT=Path(__file__).resolve().parents[1]
def write_csv(path,fields,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader();w.writerows(rows)
def get_csv(path,encoding,delimiter=','):
    with Path(path).open(encoding=encoding,newline='') as f:return list(csv.DictReader(f,delimiter=delimiter))
def prepare_geography(path,target):
    rows=get_csv(path,'cp1252')
    fields=['Continent','Region Name','Intermediate Region Name','Land Locked Developing Countries (LLDC)']
    counts=collections.Counter(tuple(r[f].strip() or '(blank)' for f in fields) for r in rows if r['Sub-region Code'].strip())
    out=[dict(zip(fields,k),**{'Country entries':n}) for k,n in sorted(counts.items())]
    write_csv(target,fields+['Country entries'],out)
    return len(rows),sum(counts.values())
def prepare_fact_checks(path,target):
    rows=get_csv(path,'utf-8-sig',';')
    counts=collections.defaultdict(lambda:[0,0])
    urls=set()
    for r in rows:
        url=r['url'].strip()
        if not url or url in urls:raise ValueError('Missing or duplicate private URL in source')
        urls.add(url)
        key=(r['source_name'].strip(),r['categories'].strip() or '(blank)')
        counts[key][0]+=1
        counts[key][1]+=bool(r['video_link'].strip())
    fields=['Source','Category','Checks','Video links']
    out=[dict(zip(fields,(*k,*v))) for k,v in sorted(counts.items())]
    write_csv(target,fields,out)
    return len(rows),sum(v[1] for v in counts.values())
def prepare_finance(path,target):
    import openpyxl
    with closing(openpyxl.load_workbook(path,data_only=True,read_only=True)) as wb:
        ws=wb['Sheet1'];cells=iter(ws.values);header=[str(x).strip() for x in next(cells)]
        fields=['Segment','Country','Product','Discount Band','Units Sold','Sales','Profit','Year','Month Number','Month']
        counts=collections.defaultdict(lambda:[0,Decimal('0'),Decimal('0'),0])
        raw=0
        def fixed(x):return Decimal(str(x)).quantize(Decimal('0.0001'),rounding=ROUND_HALF_EVEN)
        for row in cells:
            if all(x is None for x in row):continue
            r=dict(zip(header,row));raw+=1
            if r['Product']=='Montana':continue
            key=(str(r['Segment']).upper(),str(r['Country']),str(r['Product']),'Not applicable' if r['Discount Band']=='None' else str(r['Discount Band']),int(r['Year']),int(r['Month Number']),str(r['Month Name']))
            a=counts[key];a[0]+=int(round(r['Units Sold']));a[1]+=fixed(r['Sales']);a[2]+=fixed(r['Profit']);a[3]+=1
    out=[]
    for k,v in sorted(counts.items()):
        out.append(dict(zip(fields,[*k[:4],*v[:3],*k[4:]]),**{'Transactions':v[3]}))
    write_csv(target,fields+['Transactions'],out)
    return raw,sum(v[3] for v in counts.values())
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--countries',type=Path,required=True);p.add_argument('--fact-checks',type=Path,required=True);p.add_argument('--finance',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT/'data');a=p.parse_args()
    result={'geography':prepare_geography(a.countries,a.out/'geography.csv'),'fact_checks':prepare_fact_checks(a.fact_checks,a.out/'fact_checks.csv'),'finance':prepare_finance(a.finance,a.out/'finance.csv')}
    print(json.dumps(result,indent=2)); print('Shareable aggregate CSVs created. No private text or URLs copied.')
if __name__=='__main__':main()
