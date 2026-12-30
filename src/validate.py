"""Independent reconciliation of committed data, without requiring Power BI."""
from __future__ import annotations
import csv,json,collections
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows(stem):
    with (ROOT/'data'/f'{stem}.csv').open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def metrics():
    geo=rows('geography');checks=rows('fact_checks');finance=rows('finance')
    def sumint(rs,key):return sum(int(x[key]) for x in rs)
    def usd(rs,key):return str(sum(Decimal(x[key]) for x in rs).quantize(Decimal('0.01'),rounding=ROUND_HALF_EVEN))
    profit_by_product=collections.defaultdict(Decimal)
    for row in finance:profit_by_product[row['Product']]+=Decimal(row['Profit'])
    out={'geography':{'groups':len(geo),'valid_entries':sumint(geo,'Country entries')},'fact_checks':{'source_category_groups':len(checks),'checks':sumint(checks,'Checks'),'video_links':sumint(checks,'Video links'),'sources':len({r['Source'] for r in checks})},'finance':{'aggregate_rows':len(finance),'transactions':sumint(finance,'Transactions'),'sales_usd':usd(finance,'Sales'),'profit_usd':usd(finance,'Profit'),'units_sold':sumint(finance,'Units Sold'),'top_profit_product':max(profit_by_product,key=profit_by_product.get),'countries':len({r['Country'] for r in finance}),'years':sorted({int(r['Year']) for r in finance})}}
    return out
def main():
    m=metrics()
    expected={'geography':249,'checks':4921,'videos':996,'transactions':607,'sales_usd':'103335548.38','profit_usd':'14778947.38'}
    actual={'geography':m['geography']['valid_entries'],'checks':m['fact_checks']['checks'],'videos':m['fact_checks']['video_links'],'transactions':m['finance']['transactions'],'sales_usd':m['finance']['sales_usd'],'profit_usd':m['finance']['profit_usd']}
    if expected!=actual:raise SystemExit(f'Reconciliation failed: {actual}')
    print(json.dumps(m,indent=2))
if __name__=='__main__':main()
