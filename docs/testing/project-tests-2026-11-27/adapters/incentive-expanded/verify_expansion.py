"""交付审计：检验证据链、保留素材、分类、生成确定性；不判断语义正确。"""
import argparse,json,hashlib,csv,sys,re
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
E=Path(__file__).resolve().parent;B=E.parent
sys.path.insert(0,'${CODEX_HOME}/skills/competitor-analysis')
from competitor_analysis_skill.analysis import validate_analysis
from competitor_analysis_skill.classification import classify_assets
from PIL import Image
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
class DOM(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.cards=[];self.cases=[];self.deep=[];self.img=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  for key,l in [('data-material-id',self.cards),('data-case-id',self.cases),('data-deep-case',self.deep)]:
   if a.get(key):l.append(a[key])
  if tag=='img' and 'asset-image' in a.get('class',''):self.img.append(a['src'])
  if tag=='a' and a.get('href'):self.links.append(a['href'])
def run(out,comparison=None):
 checks=[]
 def ok(name,condition):
  if not condition:raise AssertionError(name)
  checks.append(name)
 d=read(out/'report_data.json');old=read(E/'phase1_archive/report_data.json');m=d['materials'];ids={x['id'] for x in m};c=d['presentation']['case_research'];flow=d['presentation']['flow_plan']
 ok('30 unique concrete cases / 15 Apps / 8 types',len(c)==len({x['id'] for x in c})==30 and len({x['app'] for x in c})==15 and len(flow['types'])==8)
 ok('10 authored deep analyses',len([x for x in c if x['deep_analysis'] and len(x['deep_analysis'])==5])==10)
 ok('103 unique accepted complete screens',len(m)==len(ids)==103 and len({x['content_sha256'] for x in m})==103 and all(x['collection_status']=='collected' and x['semantic_status']=='accepted' and x['quality_status']=='accepted' for x in m))
 ok('21 UI cases and 9 text cases',Counter(bool(x['evidence_material_ids']) for x in c)=={True:21,False:9})
 ok('old23 image hashes retained',all(next(n for n in m if n['id']==x['id'])['content_sha256']==x['content_sha256'] for x in old['materials']))
 labels={x['material_id']:x['labels'] for x in d['classification']['material_labels']}
 ok('source months and render taxonomy',all(re.match(r'^20\d\d-(0[1-9]|1[0-2])$',v['source_month']) and v['render_state']=='loaded_complete' for v in labels.values()))
 for x in m:
  p=out/x['image_path'];ok('asset '+x['id'],p.is_file() and sha(p)==x['content_sha256'])
  with Image.open(p) as im:im.verify()
 classify_assets(m,d['classification']);validate_analysis(d['analysis'],m,d['classification'],True);ok('native classification and analysis v2 validate',True)
 nodes=[s['material_id'] for t in flow['types'] for cc in t['cases'] for q in cc['sequences'] for s in q['steps'] if s['kind']=='image']
 ok('all image steps exactly once',len(nodes)==103 and set(nodes)==ids)
 for n in [1,2]:
  p=E/f'formal/batch-{n:02d}';src=read(p/'sources-input.json');caps=read(p/'captures-input.json')['captures'];rv=read(p/'reviews-input.json')['reviews'];mat=read(p/'reviewed/reviewed_materials.json')['materials']
  aids={x['id'] for x in src['source_attempts']};cids={x['id'] for x in src['candidates']};cpids={x['id'] for x in caps};rids={x['target_id'] for x in rv}
  ok(f'batch{n} pool≤50 and capture-review-material identity',len(cids)<=50 and len(mat)==len(caps)==len(rv)==len(cids) and rids==cpids and all(x['source_attempt_id'] in aids and x['source_candidate_id'] in cids for x in caps) and {x['capture_id'] for x in mat}==cpids)
  ok(f'batch{n} access-preparation present',bool(src['access_preparation']['checks']) and src['access_preparation']['decision']['status']=='not_required')
 h=(out/'report.html').read_text();dom=DOM();dom.feed(h)
 ok('HTML hierarchy/card/deep count and unique IDs',len(dom.cases)==30 and len(dom.cards)==103 and len(dom.deep)==10 and set(dom.cards)==ids and len(dom.ids)==len(set(dom.ids)))
 ok('all internal evidence links resolve',all(href[1:] in dom.ids for href in dom.links if href.startswith('#')))
 ok('all local audit links resolve',all((out/href).is_file() for href in dom.links if href.startswith('audit/')))
 ok('no false loading badge', '加载状态受限' not in h)
 ok('closed evidence, costs and deep by default',not re.search(r'<details[^>]*\sopen[\s=>]',h))
 ok('matrices and per-case docs',len(list(csv.DictReader((B/'02_mechanism_matrix.csv').open(encoding='utf-8-sig'))))==30 and all((B/'01_case_studies'/f'{cc["id"]}.md').is_file() for cc in c))
 ok('discovery status partitions',Counter(x['candidate_status'] for x in read(E/'inputs/discovery-ledger.json'))=={'accepted':80,'not_reviewed':802})
 skill=Path('${CODEX_HOME}/skills/competitor-analysis')
 audit=read(B/'03_evidence/skill_audit/comparison.json')
 ok('all11 installed Skill hashes unchanged',len(audit)==11 and all(sha(skill/x['path'])==x['local_sha256'] for x in audit))
 ok('merged App fallback unique and consistent',len(d['fallback_requests'])==15 and len({x['product_name'] for x in d['fallback_requests']})==15 and Counter(x['status'] for x in d['fallback_requests'])=={'resolved':13,'open':2})
 if comparison:
  ok('deterministic generated HTML',sha(out/'report.html')==sha(comparison/'report.html'))
  ok('deterministic report data',read(out/'report_data.json')==read(comparison/'report_data.json'))
 result=dict(status='passed',checks_passed=len(checks),checks=checks,counts=d['presentation']['counts'],boundary='结构和资产检查，不替代Agent语义判断或真实App兑现验证。')
 (E/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=E/'staging_report');p.add_argument('--compare',type=Path);a=p.parse_args();run(a.output,a.compare)
