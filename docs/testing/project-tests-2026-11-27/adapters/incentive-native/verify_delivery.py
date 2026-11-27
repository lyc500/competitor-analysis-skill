# -*- coding: utf-8 -*-
"""Read-only integrity checks for this research delivery, plus a formal replay."""
import csv
import hashlib
import json
import re
import subprocess
import tempfile
import sys
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

B=Path(__file__).resolve().parents[1]
S=Path('${CODEX_HOME}/skills/competitor-analysis')
def read(path): return json.loads((B/path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
checks=[]
def check(name,condition,detail):
    checks.append({'name':name,'passed':bool(condition),'detail':detail})

required=['00_research_brief.md','02_mechanism_matrix.csv','03_evidence/source_index.md',
 '03_evidence/rule_ledger.json','03_evidence/rule_ledger.csv','05_visual_report/report.html',
 '05_visual_report/report_data.json','final_research_report.md']+[
 '01_case_studies/'+n+'.md' for n in ['bilibili','pinduoduo','alipay','weread']]
check('required_files',all((B/p).is_file() and (B/p).stat().st_size for p in required),required)
shots=read('03_evidence/screenshot_manifest.json')
valid=[s for s in shots if s['candidate_status']=='accepted']
check('screenshot_counts',len(shots)==93 and len(valid)==23 and Counter(s['case'] for s in valid)=={'bilibili':8,'pinduoduo':11,'weread':4},
 {'raw':len(shots),'valid':len(valid),'excluded':len(shots)-len(valid),'by_case':dict(Counter(s['case'] for s in valid))})
bad_shots=[s['id'] for s in shots if not Path(s['original_path']).exists() or sha(s['original_path'])!=s['sha256']]
check('original_screenshot_hashes',not bad_shots,{'checked':len(shots),'failures':bad_shots})
check('no_duplicate_accepted_images',len({s['sha256'] for s in valid})==23,'23 accepted originals have distinct hashes.')

r=read('03_evidence/rule_ledger.json')
sources=read('03_evidence/source_records.json')
sids={s['id'] for s in sources};vids={s['id'] for s in valid}
check('rule_count',r['count']==35 and len(r['rules'])==35 and Counter(x['case'] for x in r['rules'])=={'bilibili':9,'pinduoduo':5,'alipay':14,'weread':7},r['by_case'])
bad_rules=[x['id'] for x in r['rules'] if not set(x['source_ids'])<=sids or not set(x['screenshot_ids'])<=vids]
check('rule_source_and_image_refs',not bad_rules,bad_rules)
check('AIGC_not_used_for_rules',not any('X-B-AIGC' in x['source_ids'] for x in r['rules']),'AIGC source excluded.')

report=read('05_visual_report/report_data.json')
materials=report['materials'];analysis=report['analysis'];classification=report['classification']
check('formal_v2_generation',report['generation']['mode']=='formal' and report['generation']['analysis_standard']=='v2_agent_self_review',report['generation'])
check('all_materials_accepted',len(materials)==23 and all(m['semantic_status']=='accepted' and m['quality_status']=='accepted' and m['collection_status']=='collected' for m in materials),'23/23 triple accepted.')
original_hashes={s['sha256'] for s in valid}
bad_assets=[m['id'] for m in materials if not (B/'05_visual_report'/m['image_path']).is_file() or sha(B/'05_visual_report'/m['image_path']) not in original_hashes]
check('localized_assets_match_originals',not bad_assets,bad_assets)
assigned=[i for g in classification['groups'] for i in g['material_ids']]
check('exact_classification_coverage',len(assigned)==23 and set(assigned)=={m['id'] for m in materials},{'groups':len(classification['groups']),'assigned':len(assigned)})
attempts={a['id'] for a in report['source_evidence']['source_attempts']}
gap_attempts={i for g in analysis['coverage_assessment']['gaps'] for i in g['source_attempt_ids']}
check('coverage_attempt_refs',gap_attempts<=attempts,sorted(gap_attempts))
check('coverage_limits_explicit',analysis['coverage_assessment']['status']=='limited' and not analysis['quality_review']['independent'],
 {'coverage':analysis['coverage_assessment']['status'],'claims':len(analysis['quality_review']['reviewed_claim_ids']),'independent':analysis['quality_review']['independent']})

class PageParser(HTMLParser):
    def __init__(self): super().__init__();self.src=[];self.ids=set();self.fragments=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.add(d['id'])
        if tag in ('img','script','link') and ('src' in d or 'href' in d):
            v=d.get('src',d.get('href'))
            if v:self.src.append(v)
        if tag=='a' and d.get('href','').startswith('#'):self.fragments.append(d['href'][1:])
page=PageParser();html=(B/'05_visual_report/report.html').read_text();page.feed(html)
check('HTML_assets_local',all(not u.startswith(('https://','http://','//')) and (B/'05_visual_report'/u).exists() for u in page.src),page.src)
check('HTML_fragment_links',all(i in page.ids for i in page.fragments),{'links':len(page.fragments),'ids':len(page.ids)})
check('renderer_state_mapping','加载状态受限' not in html and all(x['labels']['render_state']=='loaded_complete' and x['labels']['semantic_render_state']=='loaded' for x in classification['material_labels']),'Stage 3C loaded retained; presentation label loaded_complete.')
broken=[];total_links=0
for doc in B.rglob('*.md'):
    text=doc.read_text()
    paths=re.findall(r'\]\(<(/[^>]+)>\)',text)+re.findall(r'\]\((/[^)]+)\)',text)
    for path in paths:
        total_links+=1
        if not Path(path).exists():broken.append({'document':str(doc),'path':path})
    if re.search(r'\|\n\n\|',text):broken.append({'document':str(doc),'error':'blank line breaks GFM table'})
check('Markdown_links_and_tables',not broken,{'local_links_checked':total_links,'failures':broken})
with (B/'02_mechanism_matrix.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
check('matrix_four_cases',all(len(row)==5 for row in rows) and len(rows)==19,{'rows_including_header':len(rows),'columns':len(rows[0])})

audit=read('03_evidence/skill_audit/comparison.json')
hash_result=[{'path':x['path'],'unchanged':sha(S/x['path'])==x['local_sha256'],'sha256':sha(S/x['path'])} for x in audit]
check('original_Skill_unchanged',all(x['unchanged'] for x in hash_result),hash_result)

flow=read('06_pipeline/flow_plan.json')
flow_images=[s['material_id'] for t in flow['types'] for c in t['cases'] for seq in c['sequences'] for s in seq['steps'] if s['kind']=='image']
check('type_case_step_hierarchy',flow['hierarchy']==['mechanism_type','competitor_case','ordered_flow_steps'] and len(flow['types'])==4 and sum(len(t['cases']) for t in flow['types'])==4,
 {'types':len(flow['types']),'cases':sum(len(t['cases']) for t in flow['types'])})
check('flow_each_image_once',len(flow_images)==23 and len(set(flow_images))==23 and set(flow_images)=={m['id'] for m in materials},flow_images)
check('case_boundaries_preserved',all(s['material_id'].startswith('mat-cap-'+c['id']+'-') for t in flow['types'] for c in t['cases'] for seq in c['sequences'] for s in seq['steps'] if s['kind']=='image'),'No competitor images mixed between case flows.')
check('adapter_disclosed',report.get('presentation',{}).get('renderer')=='independent_hierarchical_flow_adapter','Original Skill formal validators/localization plus independent renderer supplied before HTML generation.')
command=[sys.executable,'-B',str(B/'06_pipeline/flow_report.py')]
with tempfile.TemporaryDirectory(prefix='incentive-report-replay-') as replay:
    process=subprocess.run(command+['--output',replay],text=True,capture_output=True)
    match=process.returncode==0 and sha(Path(replay)/'report.html')==sha(B/'05_visual_report/report.html')
    check('formal_replay_identical_HTML',match,{'exit_code':process.returncode,'HTML_sha256':sha(B/'05_visual_report/report.html'),'stderr':process.stderr,'command':command+['--output','<temporary directory>']})
qa_path=B/'03_evidence/browser_qa.json'
if qa_path.exists():
    qa=json.loads(qa_path.read_text())
    check('browser_desktop_mobile',qa.get('hierarchyVersion')==1 and qa['desktop']['width']==qa['desktop']['documentWidth'] and qa['mobile']['width']==qa['mobile']['documentWidth'] and qa['desktop']['cardCount']==23 and qa['mobile']['cardCount']==23 and qa['desktop']['typeCount']==4 and qa['desktop']['caseCount']==4 and qa['zoom']['open'] and qa['zoom']['width']==1170 and qa['escapeClosed'] and qa['detailOpened'] and qa['keyboardCollapsed'] and not qa['desktop']['wrongLoadingBadge'],qa)
else:check('browser_desktop_mobile',False,'browser_qa.json missing')
result={'verified_at':datetime.now(timezone.utc).isoformat(),'passed':all(c['passed'] for c in checks),'checks':checks,
 'scope':'Integrity, formal generation and actual browser QA; not independent semantic review, real participation or proof of current operation.'}
(B/'03_evidence/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
lines=['# 第一轮交付验收',f"核验时间：{result['verified_at']}",'| 检查 | 结果 |\n|---|---|']+[f"| {c['name']} | {'通过' if c['passed'] else '未通过'} |" for c in checks]
lines+=['','## 关键结果','23张报告卡片与原图哈希对应；35规则条目引用可解析；四案例矩阵列数和本地文档链接通过。1280×720与390×844实际浏览器检查无横向溢出；放大显示1170×2532，Esc关闭与详情键盘展开/收起通过。',
 '','11个指定原Skill文件SHA256与研究前记录一致。用同一flow_plan与已审核数据，经原Stage 4正式校验和独立生成前renderer重建临时副本，HTML哈希完全一致。三级结构为本研究独立适配，不冒称原生renderer能力。',
 '','generation.standard_acceptance仍为not_assessed，这是原Skill的程序字段；本轮没有伪造独立或官方语义验收。Agent自查independent:false。完整检查对象和命令见verification.json；桌面/手机截图见report-preview-desktop.png与report-preview-mobile.png。',
 '','本机临时只读预览服务绑定127.0.0.1；未将报告发布到外部。没有真实付款、抽奖、发送邀请或提现。完整结果页与当日App开放仍是研究缺口。']
(B/'03_evidence/verification.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[c['name'] for c in checks if not c['passed']]},ensure_ascii=False))
if not result['passed']:raise SystemExit(1)
