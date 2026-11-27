"""Artifact integrity checks; semantic conclusions remain Agent self-review."""
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,sys
from prepare import N,B,read,save
from competitor_analysis_skill.classification import classify_assets
from competitor_analysis_skill.analysis import validate_analysis
class DOM(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.images=[];self.cases=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a' and 'href' in d:self.hrefs.append(d['href'])
  if t=='img':self.images.append(d)
  if 'data-case-id' in d:self.cases.append(d['data-case-id'])
def verify():
 checks=[];d=read(N/'report/report_data.json');mats=d['materials'];plan=d['classification'];analysis=d['analysis']
 classify_assets(mats,plan);validate_analysis(analysis,mats,plan,require_detailed_coverage=True);checks.append('original Skill classification v2 and analysis v2 contracts passed')
 assert len(mats)==45 and len({m['id'] for m in mats})==45
 assert all(m['quality_status']==m['semantic_status']=='accepted' and m['collection_status']=='collected' for m in mats)
 assert len({m['product_name'] for m in mats})==11
 checks.append('45 accepted materials, 11 products; 12 visual cases including one ordinary purchase reference')
 h=DOM();h.feed((N/'report/report.html').read_text());assert len(h.ids)==len(set(h.ids));assert len(h.cases)==len(set(h.cases))==12
 assert len(h.images)==46 # 45 material images plus initially empty zoom viewer
 mids={m['id'] for m in mats};shown=[s['material_id'] for t in d['presentation']['flow_plan']['types'] for c in t['cases'] for q in c['sequences'] for s in q['steps'] if s['kind']=='image'];assert len(shown)==45 and set(shown)==mids
 for u in h.hrefs:
  if u.startswith('#'):assert u[1:] in h.ids, u
  elif not u.startswith(('http:','https:')) and u!='audit/verification.json':assert (N/'report'/u).is_file(),u
 for im in h.images:
  if im.get('src'):assert (N/'report'/im['src']).is_file(),im['src']
 checks.append('all anchors, image references and local audit links resolve; every image appears once')
 original=read(N/'inputs/report-input.json');origmap={m['id']:m for m in original['materials']}
 for m in mats:assert hashlib.sha256((N/'report'/m['image_path']).read_bytes()).hexdigest()==hashlib.sha256(Path(origmap[m['id']]['image_path']).read_bytes()).hexdigest()
 checks.append('all 45 copied images match source bytes; original proportions retained')
 ss=read(N/'pipeline/formal/sources-input.json');cs=read(N/'pipeline/formal/captures-input.json')['captures'];rv=read(N/'pipeline/formal/reviews-input.json')['reviews'];cmap={c['id']:c for c in cs};smap={c['id']:c for c in ss['candidates']};amap={a['id']:a for a in ss['source_attempts']};rmap={r['target_id']:r for r in rv}
 assert len(ss['candidate_pool'])==35<=50
 for m in mats:
  if not m['id'].startswith('mat-cap-v2-'):continue
  c=cmap[m['capture_id']];s=smap[c['source_candidate_id']];assert s['source_attempt_id']==c['source_attempt_id'] in amap;assert rmap[c['id']]['semantic_status']=='accepted';assert m['source_candidate_id']==s['id']
 assert Counter(r['semantic_status'] for r in rv)=={'accepted':22,'rejected':13}
 checks.append('new attempt → candidate → capture → semantic review → material → classification chain resolves; 22 accepted / 13 rejected')
 old=read(N/'inputs/v1-preservation-hashes.json');changed=[]
 for rel,digest in old.items():
  p=B/rel
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:changed.append(rel)
 assert not changed,changed
 checks.append(f'all {len(old)} original V1 files have identical SHA256 values')
 result=dict(checked_at=datetime.now(timezone.utc).isoformat(),status='passed',checks=checks,semantic_review=dict(review_type='agent_self_review',independent=False),browser_qa='browser-qa.json',network_qa='lan-access.json',v1_changed_files=changed)
 save(N/'reviews/verification.json',result);save(N/'report/audit/verification.json',result);print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':verify()
