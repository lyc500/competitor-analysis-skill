"""累计30案例：独立结构化适配，调用原Skill正式校验并在生成前供给renderer。"""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import argparse, csv, hashlib, json, shutil, sys
E=Path(__file__).resolve().parent; B=E.parent; P=B/'06_pipeline'
sys.path.insert(0,str(E));sys.path.insert(0,str(P))
sys.path.insert(0,'${CODEX_HOME}/skills/competitor-analysis')
from editorial import CASE_DECISIONS, DEEP, COMPARISONS, OPPORTUNITIES
from case_specs import TYPES
from competitor_analysis_skill import report_bundle
from expansion_renderer import render_expansion
def read(p):return json.loads(p.read_text())
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def claim(cid,text,mids,refs,kind='inference',recommendation=None,applicability=None,limitations=None):
 d=dict(id=cid,kind=kind,statement=text,evidence_refs=[dict(kind='material',id=m) for m in mids],analysis_refs=refs)
 if kind=='inference':d.update(recommendation=recommendation,applicability=applicability,limitations=limitations)
 return d
def allclaims(x):
 if isinstance(x,dict):
  if {'kind','evidence_refs','analysis_refs'}<=set(x):yield x['id']
  for v in x.values():yield from allclaims(v)
 elif isinstance(x,list):
  for v in x:yield from allclaims(v)

def prepare():
 old=read(E/'phase1_archive/report_data.json'); cases=read(E/'research_supplement.json')['cases']; flow=read(E/'flow_plan.json')
 oldm=deepcopy(old['materials'])
 for m in oldm:m['image_path']=str((B/'05_visual_report'/m['image_path']).resolve())
 materials=oldm+read(E/'new-reviewed-materials.json')['materials'];byid={m['id']:m for m in materials}
 obs=old['analysis']['analysis_process']['material_observations']+read(E/'material-observations.json');obmap={x['material_id']:x for x in obs}
 labels=deepcopy(old['classification']['material_labels'])+[dict(material_id=k,labels=v) for k,v in read(E/'material-labels.json').items()]
 # Stage3C uses semantic `loaded`; the report taxonomy uses `loaded_complete`.
 # Preserve both instead of mislabelling complete screens as restricted.
 for item in labels:
  lab=item['labels']
  if item['material_id'].startswith('mat-cap-e-'):
   assert lab['render_state']=='loaded'
   lab.update(semantic_render_state='loaded',render_state='loaded_complete',version_status='historical_version')
   if lab['case_id']=='tomato-listen':lab.update(login_state='logged_out',semantic_login_state='logged_out_complete')
 for m in materials[len(oldm):]:
  m['region']='中文界面（地区未核实）' if m['product_name']=='多邻国' else '中国大陆（页面语境）'
 groupids={};flat=[]
 for t in flow['types']:
  for c in t['cases']:
   flat.append(c);groupids[c['id']]=[s['material_id'] for q in c['sequences'] for s in q['steps'] if s['kind']=='image']
 assert len(cases)==len(flat)==30 and len(materials)==103 and len(set(byid))==103
 assert set(DEEP)=={c['id'] for c in cases if c['deep']}
 assert sum(map(len,groupids.values()))==103
 groups=[];gclaims=[]
 for fc in flat:
  c=next(x for x in cases if x['id']==fc['id']);ids=groupids[c['id']];decision,business,visual,applicable=CASE_DECISIONS[c['id']]
  c['design_decision']=decision;c['business']='机制推断：'+business+' 无官方效果数据。';c['visual_analysis']=visual;c['applicability']=applicable
  c['evidence_material_ids']=ids;c['last_checked']='2026-11-13'
  c['deep_analysis']=DEEP.get(c['id'])
  c['evidence_level']='历史App单屏' if ids else text_kind(c['id'])
  c['probability_boundary']=probability(c['id'])
  if not ids:continue
  groups.append(dict(id=fc['group_id'],name=fc['title'],reason='用户确认的最小阅读单元：一个具体玩法及其有序页面；分支和缺口不跨产品补齐。',material_ids=ids,
   audit=dict(inclusion_criteria='真实完整的App单屏且属于本案例的明确流程节点；教程、确认和预览分别注明。',shared_mechanism=c['mechanism'],adjacent_difference='相同类型下保持不同App案例独立；同App的档位、奖池和普通签到不重复计案例。',member_reasons=[dict(material_id=m,reason='本案节点：'+'；'.join(obmap[m]['visible_facts'])) for m in ids])))
  gclaims.append(dict(group_id=fc['group_id'],takeaway=claim('takeaway-'+c['id'],visual,ids,[obmap[i]['id'] for i in ids],recommendation=decision,applicability=applicable,limitations=c['gaps'])))
 comparisons=[]
 for cid,title,cids,findings,judgment,recommendation,applicable,tradeoffs,boundaries in COMPARISONS:
  ids=[m for c in cids for m in groupids[c]]
  comparisons.append(dict(id='cmp-'+cid,material_ids=ids,comparison_findings=findings,design_judgment=judgment,recommendation=recommendation,applicability=applicable,tradeoffs=tradeoffs,evidence_boundaries=boundaries))
 assert set(m for c in comparisons for m in c['material_ids'])==set(byid)
 mclaims=deepcopy(old['analysis']['materials'])
 for ob in obs[len(oldm):]:
  mclaims.append(dict(material_id=ob['material_id'],insight=claim('insight-'+ob['id'], '；'.join(ob['visible_facts']),[ob['material_id']],[ob['id']],kind='observation')))
 question='主流App如何用目标、资源和反馈组织持续参与，用户投入与奖励兑现有什么差距，哪些机制可迁移到直播内容平台？'
 overall=claim('overall-expansion','持续参与既可依靠成长、连续目标和身份，也可依靠随机机会与现金进度；设计差异集中在剩余投入是否可理解、奖励能否回到用户原本的内容兴趣。资源奖励、兑换资格与最终到账必须分别表达。',[groupids[c][0] for c in ['jd-orchard','duolingo-streak','qqmusic-level','pinduoduo','netease-cloudbeans']],['cmp-growth','cmp-commit','cmp-identity','cmp-cash'],recommendation='直播平台先验证可恢复的短周期挑战、主题成长和可实际使用的内容权益，再试有固定上限的可选协作；付费、补款和随机兑现条件提前说清。',applicability='本轮历史主流App机制的小样本方向参考，具体直播方案需结合用户与供给验证。',limitations='没有连续实测、增长实验或研究者本人兑现；不同版本不可横向计算平均收益。')
 findings=[]
 for p in OPPORTUNITIES:
  ids=[groupids[c][0] for c in p['cases'] if groupids[c]]
  refs=sorted({obmap[m]['id'] for m in ids})
  findings.append(claim('op-'+p['id'],p['title']+'：'+p['problem'],ids,refs,recommendation=p['cost']+' '+p['reward'],applicability=p['value']+' 验证：'+p['metrics'],limitations=p['risk']))
 questions=[claim('q-fulfil','哪些奖励在用户正常内容消费下确实可获得并被使用，而非只完成任务或显示余额？',[groupids[c][0] for c in ['netease-cloudbeans','pinduoduo']],['cmp-cash','cmp-points'],kind='question'),
  claim('q-quality','目标完成后，用户是否愿意继续观看和互动，是否出现挂机、刷评论或邀请打扰？',[groupids[c][0] for c in ['duolingo-streak','qqmusic-points']],['cmp-commit','cmp-points'],kind='question')]
 analysis=dict(schema_version=2,title='主流 App 激励型玩法机制与用户参与体验调研',research=dict(question=question,scope='累计30个具体玩法、15个主流App、8类机制；21个案例有103张有效历史单屏，9个案例仅资料流程；10个重点深析。',goals=['按类型、案例、步骤连续理解具体玩法。','比较五类投入、随机与条件奖励、兑现和失败边界。','提出可追溯的直播平台设计假设。'],constraints=['不支付、不邀请、不提现；不把宣传面值等同收益。','保留第一轮原始证据与流程，不修改原Skill。']),overall=overall,groups=gclaims,materials=mclaims,synthesis=dict(findings=findings,validation_questions=questions),analysis_process=dict(material_observations=obs,comparisons=comparisons),
  coverage_assessment=dict(status='limited',summary='小样本方向参考：核心问题可跨App比较；30是具体玩法目录数，不是30条完整实测闭环。公益与直播类缺有效单屏，最终兑现证据普遍不足。',research_question=question,questions=[dict(id='coverage-'+c['id'],question=COMPARISONS[n][1],material_ids=c['material_ids'],comparison_ids=[c['id']],strategies=c['comparison_findings'],status='comparable') for n,c in enumerate(comparisons)],gaps=[dict(reason='evidence_boundary',detail='所有页面按研究重建顺序，不是连续实测；没有研究者本人付款、到账、发货或收货。',question_ids=['coverage-'+c['id'] for c in comparisons],source_attempt_ids=[]),dict(reason='discovery_insufficient',detail='支付宝公益、2025五福、碰碰街区、两类直播抽奖、淘宝历史抽装扮和京东历史种豆共9案无合格App单屏；有的只能读取官方搜索索引。',question_ids=['coverage-cmp-growth','coverage-cmp-cash'],source_attempt_ids=[]),dict(reason='pending_review',detail='扩展发现882个唯一来源URL，正式分批审核80个选定单屏；其余未完成统一准入，不计有效材料。不是来源耗尽。',question_ids=['coverage-cmp-growth','coverage-cmp-points'],source_attempt_ids=[])],user_decision=dict(status='not_required',research_question=question,provenance='not_required')),
  information_gaps=[dict(section=c['app']+' · '+c['name'],status='unknown',reason=c['gaps']) for c in cases],methodology=[dict(title='来源与视觉证据',text='复用会员浏览器已验证的UI Notes App库、OCR查询和详情原图；先保留发现，再逐图准入。官方规则、合作方说明、第三方历史经验及搜索索引分别标识。'),dict(title='正式交接',text='新增80图按45和35分成两个不超过50候选的Stage3C批次；原23图保留。分类与analysis v2由原Skill正式校验，独立renderer在生成前接入。'),dict(title='样本范围',text='优先主流App，没有用知名度替代页面匹配审核；不同档位、勋章、弹窗和普通签到不拆成独立案例。'),dict(title='推断限制',text='平台业务目标、心理机制及直播机会均为设计推断，不是官方增长结论或因果验证。')])
 analysis['quality_review']=dict(review_type='agent_self_review',independent=False,reviewed_claim_ids=list(allclaims(analysis)),checks={k:True for k in ['evidence_supported','reference_value_clear','research_relevant','exceptions_considered','duplicates_resolved','generic_claims_removed']},edits=[dict(candidate_id='taobao-orchard-reward',action='rewritten',before='抽中零食礼盒',after='抽中零食种子，成熟后才能兑换礼盒',reason='结果画面获得的是成长目标，不是实物兑现。'),dict(candidate_id='netease-redemption',action='rewritten',before='29云贝领咖啡',after='29云贝抵10元后仍需支付59元',reason='补款属于实际投入，不能忽略。')],notes=['逐图事实沿用原始视觉审核并与本轮判断对照；规则和历史经验不冒充App图。','保留拼多多进行中阻塞、多多果园兑换段、QQ身份分享、淘宝教程等例外，不补成实测闭环。','自查不是独立验证；Python只验证结构和引用。'])
 classification=dict(schema_version=2,classification_dimension='玩法类型 → 具体竞品玩法 → 有序页面流程',classification_reason='根据用户确认的阅读结构组织；正式非空组对应有UI的具体案例，9个文本案留在外层flow_plan，不制造空素材组。',comparison_basis=dict(primary_dimension='具体玩法的过程与投入/兑现关系。',rationale='先看完整案例再横向比较，按实际机制归类。',scope='8类30案，21案103图及9个资料流程。'),groups=groups,material_labels=labels)
 new_sources=[read(E/f'formal/batch-{n:02d}/sources-input.json') for n in [1,2]]
 source_evidence=dict(source_attempts=old['source_evidence']['source_attempts']+read(E/'source-attempts.json'),candidates=old['source_evidence']['candidates']+[c for b in new_sources for c in b['candidates']],batch_registers=['07_expansion/formal/batch-01/sources-input.json','07_expansion/formal/batch-02/sources-input.json'],discovery_ledger='07_expansion/inputs/discovery-ledger.json',scope='分批原始登记保持各自容量和访问准备；本对象是累计显示索引，不是新的候选采集池。')
 discovery=read(E/'inputs/discovery-ledger.json');apps=list(dict.fromkeys(c['app'] for c in cases));uiapps={c['app'] for c in cases if groupids[c['id']]}
 counts=dict(cases=30,types=len(flow['types']),apps=len(apps),cases_with_ui=sum(bool(v) for v in groupids.values()),text_only_cases=sum(not v for v in groupids.values()),valid_materials=103,retained_materials=23,new_valid_materials=80,deep_cases=10,apps_with_ui=len(uiapps),apps_without_ui=len(set(apps)-uiapps),discovered_unique_urls=len(discovery),discovery_status=dict(Counter(x['candidate_status'] for x in discovery)),raw_expansion_captures=240,formal_batches=[45,35],expansion_source_access=dict(Counter(a['access_status'] for a in read(E/'source-attempts.json'))))
 # Batch-local "open" may simply mean that an App belongs to the other batch.
 # Keep raw native outputs untouched; aggregate only at this merged report scope.
 fallback=[dict(product_name=app,target_page='激励玩法参与全流程',status='resolved' if app in uiapps else 'open',reason='累计池有已审核的有效App单屏；个案缺口仍单列。' if app in uiapps else '累计池没有通过完整单屏准入的App素材；仅保留资料流程。',allowed_methods=['user_upload','device_capture']) for app in apps]
 payload=dict(task=read(E/'task.json'),materials=materials,classification=classification,analysis=analysis,source_evidence=source_evidence,fallback_requests=fallback,evidence_statistics=dict(retained_round=old['evidence_statistics'],expansion=counts,fallback=dict(resolved=len(uiapps),open=len(set(apps)-uiapps))),coverage_boundary=analysis['coverage_assessment']['summary'],presentation=dict(renderer='independent_expansion_flow_adapter',flow_plan=flow,case_research=cases,deep_cases=list(DEEP),counts=counts,original_Skill_files_modified=False))
 save(E/'cases-final.json',dict(cases=cases));save(E/'classification-plan.json',classification);save(E/'analysis.json',analysis);save(E/'delivery-counts.json',counts);save(E/'report-input.json',payload)
 write_evidence(cases,source_evidence,counts);write_documents(cases,flow,counts,groupids,byid)
 return payload

def text_kind(cid):
 return {'alipay':'官方规则全文','antforest':'官方须知全文','alipay-manor':'公益合作方图文说明','alipay-walk':'公益合作方图文说明','alipay-fu':'官方历史规则全文','douyin-lucky':'官方搜索索引·正文未取得','bili-tianxuan':'官方活动搜索索引·正文未取得','taobao-costume':'第三方历史教程·原图未加载','jd-beans':'第三方2019历史经验索引'}[cid]
def probability(cid):
 return {'bilibili':'各档概率与高档保底未知；页面必中不等于高档保底或保本。','pinduoduo':'转盘概率、助力分配与最终人数未知。','pdd-dailydraw':'各提现面额概率与完整条件未知。','taobao-orchard':'季节页1%宣传未取得独立完整概率表；未外推长期活动。','jd-orchard':'资源转盘概率未知，40g只是单次画面。','douyin-lucky':'每场设置与中奖率未知。','bili-tianxuan':'具体奖品和中奖率未取得。','taobao-costume':'历史抽取概率和保底未知。','alipay-fu':'单人红包与盲盒结果随机，具体分布未知。'}.get(cid,'本轮未取得可计算的随机概率或保底公式；不计算期望收益。')

def write_evidence(cases,sources,counts):
 rules=deepcopy(read(B/'03_evidence/rule_ledger.json')['rules']);new=[]
 for c in cases[4:]:
  for n,s in enumerate(c['steps'],1):
   if s.get('kind')!='text':continue
   new.append(dict(id='E-'+c['id']+'-'+str(n),case_id=c['id'],statement=s['fact'],evidence_kind=c['evidence_level'],source_url=c['source'],access_boundary=c['gaps'],checked_on='2026-11-13',current_app_verified=False))
 save(B/'03_evidence/rule_ledger_expansion.json',dict(retained_rule_count=len(rules),new_text_records=len(new),count_boundary='仅为规则/资料摘记，不把逐图观察混入已核官方规则数。新记录的官方/第三方/索引支持强度分别标明。',rules=rules+new))
 save(B/'03_evidence/source_index_expansion.json',dict(counts=counts,sources=sources,text_sources=[dict(case_id=c['id'],url=c['source'],kind=c['evidence_level'],boundary=c['gaps']) for c in cases if c['source']],ui_materials_file='../07_expansion/new-reviewed-materials.json',observations_file='../07_expansion/material-observations.json'))

def write_documents(cases,flow,counts,groupids,byid):
 idx=['# 30个具体玩法案例','\n按类型、竞品、流程阅读；历史页面非连续实测。21案有103图，9案仅资料流程。\n']
 for t in flow['types']:
  idx.append('## '+t['name'])
  for fc in t['cases']:
   c=next(x for x in cases if x['id']==fc['id']);idx.append(f'- [{fc["title"]}]({c["id"]}.md) · {len(groupids[c["id"]])}图'+(' · 重点深析' if c['deep'] else '')+' · '+c['evidence_level'])
 (B/'01_case_studies/index.md').write_text('\n\n'.join(idx)+'\n')
 for c in cases:
  fc=next(x for t in flow['types'] for x in t['cases'] if x['id']==c['id'])
  rows=[f'# {c["app"]} · {c["name"]}',f'分类：{TYPES[c["type"]][0]}\n\n状态：{c["status"]}\n\n最后核对：2026-11-13；{c["version"]}\n\n证据：{c["evidence_level"]}，{len(groupids[c["id"]])}张有效单屏。', '## 机制与成本',c['mechanism']]+[f'- **{k}**：{v}' for k,v in c['costs'].items()]+['## 按步骤阅读']
  for seq in fc['sequences']:
   rows.extend(['### '+seq['name'],seq['note']])
   for s in seq['steps']:
    rows.append(f'**{s["label"]} {s["title"]}** · {s["kind"]}')
    if s['kind']=='image':
     m=byid[s['material_id']];dest=B/'04_screenshots'/c['id']/Path(m['image_path']).name;dest.parent.mkdir(parents=True,exist_ok=True)
     if not dest.exists():shutil.copyfile(m['image_path'],dest)
     rel='../04_screenshots/'+c['id']+'/'+dest.name
     rows.append(f'![{s["title"]}]({rel})\n\n来源：[{m["id"]}]({m["source_url"]})')
    if s.get('fact'):rows.append('可见事实 / 资料记载：'+s['fact'])
    if s.get('note'):rows.append('说明 / 边界：'+s['note'])
    if s.get('source_url'):rows.append('来源：'+s['source_url'])
    if s.get('rule_ids'):rows.append('规则ID：'+', '.join(s['rule_ids'])+'；对应03_evidence/rule_ledger.json。')
  rows+=['## 奖励与兑现']+[f'- **{k}**：{v}' for k,v in c['reward'].items()]+[c['probability_boundary'],'## 视觉与设计判断（推断）',c['visual_analysis'],c['design_decision'],'适用：'+c['applicability'],'## 业务目标（推断）',c['business']]
  if c['deep_analysis']:
   rows+=['## 重点深析']
   for k,v in c['deep_analysis'].items():rows.extend(['### '+k,v])
  rows+=['## 缺口与边界',c['gaps'],'未实施付款、邀请、兑换、提现或领奖；来源账号的页面状态不属于研究者实际体验。']
  (B/'01_case_studies'/f'{c["id"]}.md').write_text('\n\n'.join(rows)+'\n')
 headers=['APP','具体玩法','玩法分类','证据类型','有效图数','当前状态','金钱成本','时间成本','社交成本','任务成本','虚拟资源成本','核心机制','奖励确定性','兑现门槛','概率与保底','持续参与动力','失败与缺口','主要业务目标_推断','设计判断_推断','建议与适用条件','重点深析']
 with (B/'02_mechanism_matrix.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(headers)
  for c in cases:w.writerow([c['app'],c['name'],TYPES[c['type']][0],c['evidence_level'],len(groupids[c['id']]),c['status'],*[c['costs'][k] for k in ['金钱','时间','社交','任务','虚拟资源']],c['mechanism'],c['reward']['确定性'],c['reward']['领取/发货'],c['probability_boundary'],c['mechanism'],c['gaps'],c['business'],c['visual_analysis'],c['design_decision']+' '+c['applicability'],'是' if c['deep'] else '否'])
 brief='# 主流 APP 激励型玩法专项研究 · 累计30案例\n\n用户已确认第一轮质量并授权扩展，追加要求优先主流App。保留原4案例与原始证据。\n\n目标：理解五类投入、持续参与、随机与条件奖励、实际兑现，并形成直播平台设计假设。\n\n结构：玩法类型 → 具体竞品玩法 → 多页有序流程；跨案例比较后置。共8类、15个App、30个具体玩法，21案103张有效历史单屏，9案资料支持流程；10个重点深析。\n\n来源：UI Notes有效会员会话的App库/OCR/详情原图；再用官方规则、合作方资料、第三方历史资料补充。记录版本和访问限制。未实测当前App，历史规则不代表现行。\n\n不支付、不邀请、不提现，不把余额、资源或资格当兑现，不编造概率、人数、总时长或业务增幅。\n\n原Skill继续负责Stage3C审核交接、分类和analysis v2校验、图片复制和正式报告生成；独立数据与renderer补充多步流程、成本和深析。未改原Skill或仓库，未提交推送，未手改生成HTML。\n\n第一轮快照保存在07_expansion/phase1_archive/；扩展过程与可重生成输入在07_expansion/。正式新增候选分为45与35两批，发现882 URL与选定80材料分别计数，未宣称来源耗尽。\n'
 (B/'00_research_brief.md').write_text(brief)
 final=[brief,'## 机制比较']
 for cid,title,cids,findings,judgment,recommendation,applicable,tradeoffs,boundaries in COMPARISONS:
  final+=['### '+title]+findings+[judgment,'建议：'+recommendation,'适用：'+applicable,'取舍：'+'；'.join(tradeoffs),'边界：'+'；'.join(boundaries),'案例：'+', '.join(cids)]
 final+=['## 10个重点案例']
 for c in cases:
  if not c['deep_analysis']:continue
  final+=['### '+c['app']+' · '+c['name']]
  final += ['**'+k+'**：'+v for k,v in c['deep_analysis'].items()]
  final += ['证据：'+', '.join(c['evidence_material_ids'])]
 final+=['## 直播平台的5个设计机会（待验证）']
 for p in OPPORTUNITIES:
  final+=['### '+p['title']]+[f'**{k}**：{p[v]}' for k,v in [('用户问题','problem'),('投入','cost'),('奖励','reward'),('业务假设','value'),('验证指标','metrics'),('风险','risk')]]+['参考案例：'+', '.join(p['cases'])]
 final+=['## 建议顺序与待验证问题','先验证免费弹性挑战与内容回报，再增加资源养成和固定收益协作。付费承诺与现金随机回报需要更明确的完整条件。','下一步真正影响方案选择的是有效观看与互动的定义、内容权益供给、失败后的回归和兑现完成率；本轮无行为实验，不声称提升指标。','## 交付与复现','视觉报告：05_visual_report/report.html；30行矩阵：02_mechanism_matrix.csv；逐案文档：01_case_studies/index.md。','重生成：使用专用Python运行07_expansion/build_expansion.py --output <新目录>。该脚本在生成前提供独立renderer，原Skill正式校验保持完整。','已归档第一轮；本轮不是30条完整操作录像，9案无合格App单屏，直播和公益类以资料边界呈现。']
 (B/'final_research_report.md').write_text('\n\n'.join(final)+'\n')

def build(output):
 payload=prepare();original=report_bundle.render_report;report_bundle.render_report=render_expansion
 try:result=report_bundle.write_report_bundle(payload,output,materials_base=B,mode='formal')
 finally:report_bundle.render_report=original
 audit=output/'audit';audit.mkdir(exist_ok=True)
 for src,name in [(E/'inputs/discovery-ledger.json','discovery-ledger.json'),(E/'inputs/screenshot-manifest.json','screenshot-manifest.json'),(E/'source-attempts.json','source-attempts.json'),(B/'03_evidence/rule_ledger_expansion.json','rule-ledger.json'),(E/'delivery-counts.json','delivery-counts.json')]:shutil.copyfile(src,audit/name)
 print(json.dumps(dict(report=str(result['report_html']),validation='formal_passed',**payload['presentation']['counts']),ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=E/'staging_report');build(p.parse_args().output)
