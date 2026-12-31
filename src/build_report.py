"""Generate a portable PBIP report from the versioned aggregate CSVs."""
from __future__ import annotations
import base64,csv,json,uuid,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='https://developer.microsoft.com/json-schemas/fabric/'
TARGET=ROOT/'powerbi';REPORT=TARGET/'Analytics.Report';MODEL=TARGET/'Analytics.SemanticModel'
def ident(s):return uuid.uuid5(uuid.NAMESPACE_URL,'ifmg-powerbi-analytics-lab/'+s).hex[:20]
def lineage(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ifmg-powerbi-analytics-lab/'+s))
def dump(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def table(name,file,numeric,measures,category=None):
    raw=(ROOT/'data'/file).read_bytes()
    with (ROOT/'data'/file).open(encoding='utf-8',newline='') as f: cols=next(csv.reader(f))
    def typ(c):return numeric.get(c,'string')
    columns=[]
    for c in cols:
        col={'name':c,'dataType':typ(c),'sourceColumn':c,'summarizeBy':'none','lineageTag':lineage(name+'/'+c)}
        if typ(c)=='decimal':col['formatString']='"US$ "#,##0.00'
        if c==category:col['dataCategory']='Country'
        if c=='Month':col['sortByColumn']='Month Number'
        columns.append(col)
    enc=base64.b64encode(raw).decode()
    # Split literals to keep source control readable and avoid giant single M literals.
    chunks=[enc[i:i+4096] for i in range(0,len(enc),4096)]
    mtypes=', '.join('{'+json.dumps(c)+', '+{'string':'type text','int64':'Int64.Type','decimal':'Currency.Type'}[typ(c)]+'}' for c in cols)
    m=['let','    Raw = Binary.FromText(Text.Combine({']+['        "'+s+'"'+(',' if i<len(chunks)-1 else '') for i,s in enumerate(chunks)]+['    }, ""), BinaryEncoding.Base64),',f'    Source = Csv.Document(Raw, [Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Typed = Table.TransformColumnTypes(Headers, {'+mtypes+'}, "en-US")','in','    Typed']
    return {'name':name,'lineageTag':lineage(name),'description':'Aggregate teaching dataset; see docs/DATA_PROVENANCE.md.','columns':columns,'measures':[{'name':n,'expression':v,'formatString':fmt,'lineageTag':lineage(name+'/'+n)} for n,v,fmt in measures],'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':m}}]}
NUM='#,##0';USD='"US$ "#,##0.00';PCT='0.00%'
TABLES=[
 table('Geography','geography.csv',{'Country entries':'int64'},[('Geographic entries',"SUM('Geography'[Country entries])",NUM)]),
 table('FactChecks','fact_checks.csv',{'Checks':'int64','Video links':'int64'},[('Total checks',"SUM('FactChecks'[Checks])",NUM),('Video checks',"SUM('FactChecks'[Video links])",NUM),('No video','[Total checks] - [Video checks]',NUM),('Video coverage','DIVIDE([Video checks],[Total checks])',PCT)]),
 table('Finance','finance.csv',{'Units Sold':'int64','Sales':'decimal','Profit':'decimal','Year':'int64','Month Number':'int64','Transactions':'int64'},[('Total sales',"SUM('Finance'[Sales])",USD),('Total profit',"SUM('Finance'[Profit])",USD),('Transaction count',"SUM('Finance'[Transactions])",NUM),('Margin','DIVIDE([Total profit],[Total sales])',PCT),('Units sold',"SUM('Finance'[Units Sold])",NUM)],'Country')
]
def literal(v):return {'expr':{'Literal':{'Value':v}}}
def projection(entity,name):
    t=next(t for t in TABLES if t['name']==entity)
    kind='Measure' if name in {m['name'] for m in t['measures']} else 'Column'
    if kind=='Column' and name not in {c['name'] for c in t['columns']}:
        raise ValueError(f'Unknown field: {entity}.{name}')
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':entity}},'Property':name}},'queryRef':entity+'.'+name,'nativeQueryRef':name,'active':True}
def page(key,label,entity,visuals):
    pid=ident(key);p=REPORT/'definition/pages'/pid
    dump(p/'page.json',{'$schema':BASE+'item/report/definition/page/2.0.0/schema.json','name':pid,'displayName':label,'displayOption':'FitToPage','width':1280,'height':800})
    boxes=[]
    for i,(typ,title,x,y,w,h,roles,sort) in enumerate(visuals):
        if not (x>=0 and y>=0 and w>0 and h>0 and x+w<=1280 and y+h<=800):
            raise ValueError(f'Visual outside page: {title}')
        for xx,yy,ww,hh in boxes:
            if not (x+w<=xx or xx+ww<=x or y+h<=yy or yy+hh<=y):
                raise ValueError(f'Visual overlap: {title}')
        boxes.append((x,y,w,h));vid=ident(key+'/'+str(i));z=i*1000
        q={'queryState':{r:{'projections':[projection(entity,n) for n in names]} for r,names in roles.items()}}
        if sort:q['sortDefinition']={'sort':[{'field':projection(entity,sort)['field'],'direction':'Descending'}]}
        visual={'visualType':typ,'drillFilterOtherVisuals':True,'query':q,'visualContainerObjects':{'title':[{'properties':{'text':literal("'"+title+"'"),'show':literal('true')}}]}}
        if typ=='azureMap':visual['objects']={'bubbleLayer':[{'properties':{'show':literal('true'),'sizeByValue':literal('true')}}]}
        dump(p/'visuals'/vid/'visual.json',{'$schema':BASE+'item/report/definition/visualContainer/2.0.0/schema.json','name':vid,'position':{'x':x,'y':y,'z':z,'height':h,'width':w,'tabOrder':z},'visual':visual})
    return pid
def card(title,name,x,w=300):return ('cardVisual',title,x,16,w,105,{'Data':[name]},None)
def bar(title,category,measure,x,y,w,h):return ('barChart',title,x,y,w,h,{'Category':[category],'Y':[measure]},measure)
def build():
    # Only replace the generated report artefacts, not uploaded datasets or certificates.
    for p in (REPORT,MODEL):
        if p.exists():shutil.rmtree(p)
    dump(TARGET/'IFMG_Analytics.pbip',{'$schema':BASE+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Analytics.Report'}}],'settings':{'enableAutoRecovery':True}})
    dump(REPORT/'definition.pbir',{'$schema':BASE+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Analytics.SemanticModel'}}})
    dump(MODEL/'definition.pbism',{'$schema':BASE+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'4.2','settings':{'qnaEnabled':True}})
    dump(MODEL/'model.bim',{'compatibilityLevel':1600,'model':{'culture':'en-GB','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','dataAccessOptions':{'legacyRedirects':True,'returnErrorValuesAsNull':True},'discourageImplicitMeasures':True,'tables':TABLES}})
    dump(REPORT/'definition/version.json',{'$schema':BASE+'item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    dump(REPORT/'definition/report.json',{'$schema':BASE+'item/report/definition/report/3.0.0/schema.json','themeCollection':{}})
    g=page('geography','01 | Geography','Geography',[card('Entries with a sub-region code','Geographic entries',16,1248),bar('Entries by continent','Continent','Geographic entries',16,138,616,304),bar('Entries by region','Region Name','Geographic entries',648,138,616,304),bar('Intermediate region','Intermediate Region Name','Geographic entries',16,458,616,326),bar('Landlocked developing country flag','Land Locked Developing Countries (LLDC)','Geographic entries',648,458,616,326)])
    f=page('fact-checks','02 | Fact-checking','FactChecks',[card('Total checks','Total checks',16),card('With video link','Video checks',332),card('Without video link','No video',648),card('Video coverage','Video coverage',964),bar('Checks by source','Source','Total checks',16,138,616,300),bar('Video links by source','Source','Video checks',648,138,616,300),('tableEx','Checks by source and category',16,454,1248,330,{'Values':['Source','Category','Total checks','Video checks','Video coverage']},'Total checks')])
    p=page('finance','03 | Financial performance','Finance',[card('Total sales','Total sales',16),card('Total profit','Total profit',332),card('Profit margin','Margin',648),card('Source transactions','Transaction count',964),('columnChart','Profit by product and year',16,138,616,304,{'Category':['Product'],'Series':['Year'],'Y':['Total profit']},'Total profit'),('azureMap','Profit by country',648,138,616,304,{'Category':['Country'],'Size':['Total profit']},None),('clusteredColumnChart','Sales by segment and product',16,458,1248,326,{'Category':['Segment'],'Series':['Product'],'Y':['Total sales']},'Total sales')])
    dump(REPORT/'definition/pages/pages.json',{'$schema':BASE+'item/report/definition/pagesMetadata/1.0.0/schema.json','pageOrder':[g,f,p],'activePageName':p})
if __name__=='__main__':build();print('PBIP regenerated:',TARGET/'IFMG_Analytics.pbip')
