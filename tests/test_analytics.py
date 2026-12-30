import unittest,csv,json,base64,re,tempfile
from pathlib import Path
from decimal import Decimal
from src.validate import metrics,rows
from src.prepare import prepare_fact_checks,prepare_geography
ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'powerbi/Analytics.SemanticModel/model.bim'
PAGES=ROOT/'powerbi/Analytics.Report/definition/pages'
class DataQuality(unittest.TestCase):
    def test_geography(self):self.assertEqual(metrics()['geography']['valid_entries'],249)
    def test_geography_groups(self):self.assertTrue(all(int(r['Country entries'])>0 for r in rows('geography')))
    def test_fact_checks(self):self.assertEqual(metrics()['fact_checks']['checks'],4921)
    def test_no_invalid_video_count(self):self.assertTrue(all(0<=int(r['Video links'])<=int(r['Checks']) for r in rows('fact_checks')))
    def test_source_categories(self):self.assertEqual(metrics()['fact_checks']['source_category_groups'],19)
    def test_video_count(self):self.assertEqual(metrics()['fact_checks']['video_links'],996)
    def test_fact_check_privacy(self):self.assertEqual(set(rows('fact_checks')[0]),{'Source','Category','Checks','Video links'})
    def test_finance_filter(self):
        m=metrics()['finance'];self.assertEqual(m['transactions'],607);self.assertNotIn('Montana',{r['Product'] for r in rows('finance')})
    def test_finance_reconciliation(self):
        m=metrics()['finance'];self.assertEqual(m['sales_usd'],'103335548.38');self.assertEqual(m['profit_usd'],'14778947.38')
    def test_finance_dimensions(self):
        m=metrics()['finance'];self.assertEqual(m['top_profit_product'],'Paseo');self.assertEqual(m['countries'],5);self.assertEqual(m['years'],[2013,2014])
    def test_uppercase(self):self.assertTrue(all(r['Segment']==r['Segment'].upper() for r in rows('finance')))
    def test_duplicate_urls_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.csv';p.write_text('url;source_name;categories;video_link\nhttps://x.test;S;C;\nhttps://x.test;S;C;\n',encoding='utf-8')
            with self.assertRaises(ValueError):prepare_fact_checks(p,Path(d)/'output.csv')
    def test_video_normalisation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.csv';p.write_text('url;source_name;categories;video_link\na;S;C;  \nb;S;C;video\n',encoding='utf-8')
            self.assertEqual(prepare_fact_checks(p,Path(d)/'output.csv'),(2,1))
class ProjectQuality(unittest.TestCase):
    def setUp(self):self.tables={t['name']:t for t in json.loads(MODEL.read_text())['model']['tables']}
    def test_artifact_json(self):
        for p in (ROOT/'powerbi').rglob('*'):
            if p.suffix in {'.json','.bim','.pbip','.pbir','.pbism'}:json.loads(p.read_text())
    def test_embedded_data_exact(self):
        for name,stem in [('Geography','geography'),('FactChecks','fact_checks'),('Finance','finance')]:
            expr=self.tables[name]['partitions'][0]['source']['expression']
            enc=''.join(re.findall(r'^\s+"([A-Za-z0-9+/=]+)",?$', '\n'.join(expr),re.M))
            self.assertEqual(base64.b64decode(enc,validate=True),(ROOT/'data'/f'{stem}.csv').read_bytes())
    def test_page_order(self):
        m=json.loads((PAGES/'pages.json').read_text());self.assertEqual(len(m['pageOrder']),3);self.assertIn(m['activePageName'],m['pageOrder'])
        for p in m['pageOrder']:self.assertTrue((PAGES/p/'page.json').exists())
    def test_visual_references(self):
        for p in PAGES.rglob('visual.json'):
            for q in json.loads(p.read_text())['visual']['query']['queryState'].values():
                for pr in q['projections']:
                    kind,f=next(iter(pr['field'].items()));table=self.tables[f['Expression']['SourceRef']['Entity']]
                    self.assertIn(f['Property'],{v['name'] for v in table['measures' if kind=='Measure' else 'columns']})
    def test_layout(self):
        for p in PAGES.glob('*/page.json'):
            page=json.loads(p.read_text());rects=[]
            for vf in p.parent.rglob('visual.json'):
                v=json.loads(vf.read_text())['position'];x,y,w,h=map(v.get,['x','y','width','height'])
                self.assertTrue(x>=0 and y>=0 and x+w<=page['width'] and y+h<=page['height'])
                for xx,yy,ww,hh in rects:self.assertTrue(x+w<=xx or xx+ww<=x or y+h<=yy or yy+hh<=y)
                rects.append((x,y,w,h))
if __name__=='__main__':unittest.main()
