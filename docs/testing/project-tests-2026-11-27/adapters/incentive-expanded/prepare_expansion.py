import json,re,hashlib,sys,subprocess,copy,shutil
from pathlib import Path
from datetime import datetime,timezone
from case_specs import CASES,TYPES
E=Path(__file__).resolve().parent;B=E.parent;P=B/'06_pipeline';F=E/'formal'
sys.path.insert(0,'${CODEX_HOME}/skills/competitor-analysis')
from competitor_analysis_skill.task_contract import load_task
read=lambda p:json.loads(p.read_text())
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# Preserve first-round editable research, rather than overwriting its evidence.
for n in ['00_research_brief.md','02_mechanism_matrix.csv','final_research_report.md']:
 dst=E/'phase1_archive'/n
 if not dst.exists():shutil.copyfile(B/n,dst)
if not (E/'phase1_archive/case_studies').exists():shutil.copytree(B/'01_case_studies',E/'phase1_archive/case_studies')
raw=read(E/'inputs/captures-browser.json');by_screen={}
for x in raw:
 m=re.match(r'(.+?) App 截图 (\d+)',x['title'])
 if m:by_screen[(m[1],m[2])]=x
selected={};observations={};cases=copy.deepcopy(CASES)
# Manually authored stage judgments, in the explicitly selected screenshot order.
stage_rows={
'jd-orchard':['before_action','in_progress','after_submission','after_submission','before_action','before_action','after_submission'],
'pdd-orchard':['before_action','before_action'],
'meituan-plant':['before_action','after_submission','in_progress','in_progress','before_action'],
'eleme-orchard':['before_action','in_progress','before_action','after_submission','before_action','after_submission','in_progress'],
 'taobao-orchard':['before_action','before_action','after_submission','before_action','before_action'],
'meituan-taskhub':['after_submission','before_action','before_action','before_action','before_action','before_action'],
 'taobao-achievement':['before_action','in_progress','before_action','in_progress','before_action'],
 'taobao-coins':['before_action','after_submission','before_action','in_progress','before_action','in_progress'],
 'netease-cloudbeans':['in_progress','before_action','before_action','before_action','before_action'],
 'duolingo-streak':['after_submission','before_action','in_progress','in_progress','before_action'],
 'duo-quest':['before_action','in_progress','after_submission'],
 'kuaishou-level':['before_action','in_progress','before_action','before_action'],
 'kuaishou-beans':['before_action','after_submission','in_progress'],
 'tomato-listen':['before_action','before_action'],
 'qqmusic-points':['before_action','in_progress','before_action'],
 'qqmusic-level':['in_progress','before_action'],
 'keep-run':['before_action','before_action','before_action','before_action','before_action','before_action'],
 'pdd-dailydraw':['before_action','before_action','before_action','in_progress']}
for cc in cases:
 if cc['id'] in stage_rows:
  assert len(cc['steps'])==len(stage_rows[cc['id']])
  for ss,st in zip(cc['steps'],stage_rows[cc['id']]):ss['stage']=st

for c in cases:
 for s in c['steps']:
  if 'ref' not in s:continue
  x=by_screen[(c['app'],s['ref'])];cid='e-'+x['id'];mid='mat-cap-'+cid
  if cid in selected:raise ValueError('素材跨案例重复：'+cid)
  selected[cid]=dict(x,app=c['app'],case_id=c['id'],step=s)
  s.update(kind='image',material_id=mid)
  observations[mid]=dict(id='obs-'+cid,material_id=mid,visible_facts=[s['fact']],evidence_boundaries=[s['boundary']])
old=read(P/'research_supplement.json')['cases'];oldflow=read(P/'flow_plan.json')
oldtyp={'bilibili':'random','pinduoduo':'social','alipay':'growth','weread':'commit'}
for c in old:
 c['type']=oldtyp[c['id']];c['deep']=c['id'] in ['bilibili','pinduoduo','weread'];c['steps']=[]
 c['source']='';c['status']+=' 第一轮结论保留，2026-11-13没有重复采集。'
 c['sequences']=next(ca['sequences'] for t in oldflow['types'] for ca in t['cases'] if ca['id']==c['id'])
allcases=old+cases
assert len(allcases)==30
# Update phase-two task, leave phase-one task immutable.
task=copy.deepcopy(read(P/'task.json'))
task['raw_request']+='\n用户后续明确同意：可以了。继续将竞品搜集范围扩展到累计30个具体玩法案例。补充：尽量找一些知名度高的主流APP。\n展示：玩法类型→具体竞品→多屏有序流程。'
task['research_goal']='保留首轮4案例，累计30个具体玩法，优先主流App；比较成本、资源循环、奖励兑现，并深析10案用于直播平台增长参考。'
task['planning_strategy']='mixed';task['assumptions']=[x for x in task['assumptions'] if '仅第一阶段' not in x]+['用户已明确授权扩展到累计30案；同App不同机制才分案，档位或弹窗不分案。','优先主流App；历史数据库、官方规则、第三方用户经验和设计推断分开。','缺少有效单屏的案例以文本流程说明并留缺口，绝不补造App截图。']
apps=list(dict.fromkeys(c['app'] for c in allcases))
for a in apps:
 if a not in task['specified_products']:task['competitors'].append(dict(product_name=a,region='中国大陆 / 全球',product_type='主流App激励玩法',platform='iOS / Android',target_page=task['target_page'],planning_source='agent_planned',priority='high',reason='用户授权开放扩展并优先知名App；根据真实流程证据纳入'))
load_task(task);save(E/'task.json',task)
# Exact observed discovery records. The archive includes partial result sets, not claims of source exhaustion.
runs=[]
for p in sorted((E/'discovery').glob('*.json')):
 d=read(p)
 if isinstance(d,dict) and isinstance(d.get('pins'),list) and 'snapshot' in d:
  runs.append((p.stem,d))
attempts=[]
for slug,d in runs:
 attempts.append(dict(id='attempt-'+slug,source_type='ui_database',source_provider='UI Notes',entry_url=d.get('appUrl') or d.get('url') or 'https://uinotes.com',query_mapping={'raw_page_intent':task['target_page'],'mapped_terms':[d.get('query',slug)],'source_taxonomy_terms':['App库','OCR搜索']},actual_query=d.get('query',slug),search_mode=d.get('mode','ocr'),discovery_batch=1,web_text_accessible='unknown',browser_accessible=True,browser_interactive=True,content_available=bool(d['pins']),access_status='accessible' if d['pins'] else 'empty',observed_scope=f"已保存DOM所见{len(d['pins'])}条；查询结果可能分批加载。见discovery/{slug}.json。除明确空结果外，不宣称完整耗尽。",attempt_status='completed',failure_reason=''))
lookup={a['id']:a for a in attempts};pin_attempt={}
for slug,d in runs:
 for n,pin in enumerate(d['pins'],1):
  url=pin.get('url','');pin_attempt.setdefault(url,('attempt-'+slug,n))
now=datetime.now(timezone.utc).isoformat()
# Preserve every discovered URL and query association, including candidates never downloaded.
discovered={}
for slug,d in runs:
 for rank,pin in enumerate(d['pins'],1):
  u=pin.get('url');item=discovered.setdefault(u,dict(url=u,title=pin.get('title',''),discoveries=[]))
  item['discoveries'].append(dict(attempt_id='attempt-'+slug,rank=rank))
accepted_urls={x['detailUrl'] for x in selected.values()}
for u,d in discovered.items():d.update(candidate_status='accepted' if u in accepted_urls else 'not_reviewed',disposition_reason='已逐图审核并纳入具体案例。' if u in accepted_urls else '未完成完整单屏准入或与本次案例无足够增量；仅发现记录，未算有效截图。')
save(E/'inputs/discovery-ledger.json',list(discovered.values()))
manifest=[];candidates=[];caps=[];reviews=[]
for x in raw:
 cid='e-'+x['id'];sel=selected.get(cid)
 # Only UI Notes selected full screens enter Stage 3C; public cropped/annotated assets are archived evidence.
 status='accepted' if sel else 'not_reviewed'
 reason='已对照原图完成准入和可读性检查。' if sel else '未纳入：相邻页、重复、入口不足或尚未完成逐图准入。公共图解含裁切/标注，保留资料但不冒充完整App单屏。'
 manifest.append(dict(x,candidate_id=cid,candidate_status=status,disposition_reason=reason,sha256=hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()))
for cid,x in selected.items():
 aid,rank=pin_attempt.get(x['detailUrl'],(None,None))
 if not aid:raise ValueError('Missing actual discovery '+x['detailUrl'])
 a=lookup[aid];s=x['step'];path=Path(x['path']);stamp=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()
 candidate=dict(id=cid,source_attempt_id=aid,product_name=x['app'],target_page=task['target_page'],source_entry_url=a['entry_url'],source_detail_url=x['detailUrl'],source_asset_url=x['sourceAssetUrl'],candidate_rank=rank,candidate_status='accepted',disposition_reason=s['fact']+' '+s['boundary'],page_role='incentive_flow_'+s['ref'],interaction_stage=s['stage'],render_state='loaded')
 candidates.append(candidate)
 cap=dict(id='cap-'+cid,source_candidate_id=cid,source_attempt_id=aid,product_name=x['app'],target_page=task['target_page'],target_surface='mobile_app',discovered_source_type='ui_database',source_provider='UI Notes',source_entry_url=a['entry_url'],source_detail_url=x['detailUrl'],source_asset_url=x['sourceAssetUrl'],requested_url=x['detailUrl'],final_url=x['detailUrl'],page_title=x['title'],captured_at=stamp,capture_status='captured',screenshot_path=x['path'],width=x['width'],height=x['height'],content_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),quality_status='accepted',quality_reason='原始独立App视口完整，卡片和放大下核心目标与文字可辨。',failure_reason='',browser_name='ChatGPT in-app browser',browser_session_id='iab-3-tab-4',browser_session_kind='agent_browser',platform='iOS',collection_handoff='browser_original_asset_export')
 caps.append(cap)
 reviews.append(dict(target_id=cap['id'],target_kind='browser_capture',semantic_status='accepted',product_identity='matched',target_page_match='matched',target_surface_match='matched',page_role=candidate['page_role'],interaction_stage=s['stage'],render_state='loaded',login_state='unknown',page_completeness='complete',asset_kind='ui_page',review_reason_codes=['product_identity','target_page','interaction_stage','render_state','login_state','surface','completeness','asset_kind','visual_quality','source_context'],semantic_reason=f"产品：{x['app']}，来源App与页面一致；目标路径：{s['title']}；阶段由画面判断，非连续实测；渲染已完整；iOS移动App视口，保留原图比例与水印；单屏完整可读。可见事实：{s['fact']}。边界：{s['boundary']}。UI Notes登录仅是资料库权限，不代表目标App登录。",review_source='agent_visual_review'))
save(E/'inputs/screenshot-manifest.json',manifest)
# Stage 3C in capacity-bounded batches. No download/capture is repeated.
materials=[];fallback=[];batch_sources=[]
for i in range(0,len(caps),45):
 batch=i//45+1;dest=F/f'batch-{batch:02d}';dest.mkdir(exist_ok=True)
 sc=candidates[i:i+45];bc=caps[i:i+45];br=reviews[i:i+45];aids={x['source_attempt_id'] for x in sc};aa=[a for a in attempts if a['id'] in aids]
 checks=[dict(id='check-'+a['id'],source_attempt_id=a['id'],phase='preflight',checked_at=now,browser_session_id='iab-3-tab-4',browser_session_kind='agent_browser',browser_tab_id='4',page_open=True,search_usable=True,filter_usable=True,detail_usable=True,original_asset_usable=True,pagination_usable=True,authentication_state='authenticated',access_barrier='none',visible_scope=a['observed_scope'],coverage_impact='none',notes='本字段是实际浏览、原图下载后的交接汇总时点，不是伪造每次点击时间。实际快照和文件另存；不保存凭据。') for a in aa]
 source=dict(access_preparation=dict(schema_version=1,id=f'access-expansion-{batch}',research_scope='用户已授权累计30案例，优先主流App；已采原图分批正式审核',started_at=now,completed_at=now,relevant_source_attempt_ids=sorted(aids),checks=checks,decision=dict(status='not_required',prompted_at='',decided_at=now,restricted_source_attempt_ids=[],summary='同一已验证会员会话原图可用，无待处理认证限制；此次只交接既有原图。'),resume=dict(status='not_needed',checkpoint_candidate_ids=[],completed_candidate_ids=[],remaining_candidate_ids=[],recheck_ids=[],resumed_at='')),source_attempts=aa,candidates=sc,candidate_pool=[x['id'] for x in sc],candidate_limit=dict(max=50,unit='candidate_records',applies_to='candidate_pool',ordering_basis='按已人工审核的完整案例顺序分批交接；完整发现和未纳入记录另存，未因50上限放宽标准。',truncated_candidate_ids=[]))
 save(dest/'sources-input.json',source);save(dest/'captures-input.json',{'captures':bc,'handoff_note':'实际会员浏览器导出原图，不声称是原生批量执行器截图。'});save(dest/'reviews-input.json',{'reviews':br})
 cmd=['${CODEX_HOME}/skills/competitor-analysis/scripts/run','--task-file',str(E/'task.json'),'--sources-file',str(dest/'sources-input.json'),'--captures-file',str(dest/'captures-input.json'),'--semantic-reviews-file',str(dest/'reviews-input.json'),'--output',str(dest/'reviewed')]
 result=subprocess.run(cmd,capture_output=True,text=True);(dest/'run.log').write_text(result.stdout+'\n'+result.stderr)
 if result.returncode:print(result.stdout,result.stderr);raise SystemExit(result.returncode)
 d=read(dest/'reviewed/reviewed_materials.json')
 for m in d['materials']:
  if m.get('collection_status')!='collected':raise ValueError(m)
  m['image_path']=str((dest/'reviewed'/m['image_path']).resolve())
 materials.extend(d['materials']);fallback.extend(d['fallback_requests']);batch_sources.append(source)
# Source version/date was actually read in each detail snapshot.
labels={}
for cid,x in selected.items():
 snap=x['snapshot'];vers=re.search(r'版本[：:]\s*([^\n]+)',snap)
 # UI Notes detail DOM may list version and month in separate generics.
 month=re.search(r'link "(20\d\d)\s*年\s*(\d{1,2})\s*月"',snap);version=re.search(r'v\d+(?:\.\d+)+',snap)
 labels['mat-cap-'+cid]=dict(page_role='incentive_flow',path_stage=x['step']['title'],interaction_stage=x['step']['stage'],render_state='loaded',login_state='unknown',source_version=version.group() if version else '来源未注明',source_month=f'{month[1]}-{int(month[2]):02d}' if month else '来源月份未注明',case_id=x['case_id'],target_surface='mobile_app')
save(E/'new-reviewed-materials.json',{'materials':materials,'fallback_requests':fallback});save(E/'material-observations.json',list(observations.values()));save(E/'material-labels.json',labels)
save(E/'research_supplement.json',{'cases':allcases});save(E/'source-attempts.json',attempts)
# Outer hierarchy supports text-only cases without fake empty material groups.
flow={'schema_version':1,'hierarchy':['mechanism_type','competitor_case','ordered_flow_steps'],'sequence_boundary':'旧图与新图均按证据重建阅读顺序，不是同一次连续实测。教程、资源支线、文本资料、历史年份和缺口分别注明。','types':[]}
for typ,(name,mech) in TYPES.items():
 tt={'id':'type-'+typ,'name':name,'mechanism':mech,'cases':[]}
 for c in allcases:
  if c['type']!=typ:continue
  if c.get('sequences'):seq=c['sequences']
  else:
   steps=[]
   for n,s in enumerate(c['steps'],1):steps.append(dict(id=c['id']+'-'+str(n),label=f'{n:02d}',title=s['title'],kind=s.get('kind','text'),material_id=s.get('material_id'),note=s.get('boundary',''),fact=s['fact'],source_url=c['source']))
   steps.append(dict(id=c['id']+'-gap',label='待补',title='结果与兑现的证据边界',kind='gap',note=c['gaps']))
   seq=[dict(id=c['id']+'-main',name='参与流程' if any(s['kind']=='image' for s in steps) else '资料支持的流程 · 无有效App单屏',kind='main',note='历史页面按步骤重建；文本节点不计入截图。',steps=steps)]
  ids=[s['material_id'] for q in seq for s in q['steps'] if s['kind']=='image']
  tt['cases'].append(dict(id=c['id'],title=c['app']+' · '+c['name'],group_id='case-'+c['id'] if ids else None,sequences=seq))
 if tt['cases']:flow['types'].append(tt)
save(E/'flow_plan.json',flow)
print(json.dumps({'cases':len(allcases),'apps':apps,'new_accepted':len(materials),'deep':sum(c['deep'] for c in allcases),'sources_batches':len(batch_sources),'discovered_unique_urls':len(discovered)},ensure_ascii=False))
