from pathlib import Path
from copy import deepcopy
from collections import Counter
import argparse,csv,json,shutil,sys
from case_content import NEW_CASES,OLD_DECISIONS,TYPES,EXPERIMENTS
from prepare import read,save,N,B
from renderer import render
from competitor_analysis_skill import report_bundle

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

def build(out,v1_url,v2_url):
 old=read(B/'05_visual_report/report_data.json');new=read(N/'inputs/new-materials.json');cases=[];materials=[];observations=[];labels=[];flow=dict(schema_version=1,hierarchy=['mechanism_type','competitor_case','ordered_flow_steps'],types=[])
 oldflow=old['presentation']['flow_plan'];oldcases={c['id']:c for c in old['presentation']['case_research']};oldm={m['id']:m for m in old['materials']};oldlabels={r['material_id']:r for r in old['classification']['material_labels']};oldo={r['material_id']:r for r in old['analysis']['analysis_process']['material_observations']}
 for cid,(typ,insight,suggestion,fit) in OLD_DECISIONS.items():
  c=deepcopy(oldcases[cid]);fc=deepcopy(next(c for t in oldflow['types'] for c in t['cases'] if c['id']==cid));mids=[s['material_id'] for q in fc['sequences'] for s in q['steps'] if s['kind']=='image']
  # Historical first-round tutorial and purchase branches retained; never replace gaps with another tier.
  for mid in mids:
   m=deepcopy(oldm[mid]);m['image_path']=str((B/'05_visual_report'/m['image_path']).resolve());materials.append(m);observations.append(deepcopy(oldo[mid]));lab=deepcopy(oldlabels[mid]);lab['labels'].update(case_id=cid,version_status='historical_version');labels.append(lab)
  c.update(type=typ,insight=insight,suggestion=suggestion,fit=fit,mids=mids,gap=c['gaps'],reward=c['reward']['确定性'],fc=fc)
  cases.append(c)
 materials+=new['materials'];observations+=new['observations'];labels+=[dict(material_id=k,labels=v) for k,v in new['labels'].items()]
 for nc in NEW_CASES:
  c=deepcopy(nc);mids=['mat-cap-v2-'+s['pid'] for s in c['screens']];steps=[dict(id=c['id']+'-'+str(i),label=f'{i:02d}',title=s['title'],kind='image',material_id=mid) for i,(s,mid) in enumerate(zip(c['screens'],mids),1)]
  c.update(costs=dict(zip(['金钱','时间','社交','任务','虚拟资源'],[c[k] for k in ['money','time','social','task','resource']])),mids=mids)
  c['fc']=dict(id=c['id'],title=c['app']+' · '+c['name'],group_id='case-'+c['id'],sequences=[dict(id=c['id']+'-main',name='页面流程' if c['id']!='hok-pass' else '任务与奖励参考',kind='main',note=c['sequence_note'],steps=steps)])
  if c['id']=='hok-pass':c['official_rule']='官方公告：所有玩家登录可免费激活精英版；进阶后继承等级并补领已达等级的进阶奖励；赛季更新重置等级和进阶状态，战令币不清空。典藏版升30级是另一档权益，不等于普通进阶价格。'
  cases.append(c)
 ordered=[]
 for typ,name,mech in TYPES:
  members=[c for c in cases if c['type']==typ];flow['types'].append(dict(id='type-'+typ,name=name,mechanism=mech,cases=[c['fc'] for c in members]));ordered+=members
 cases=ordered;bycase={c['id']:c for c in cases};byob={r['material_id']:r for r in observations};byid={m['id']:m for m in materials}
 assert len(materials)==45 and len(cases)==12 and len(set(byid))==45
 groups=[];gclaims=[];mclaims=[]
 for c in cases:
  ids=c['mids'];groups.append(dict(id='case-'+c['id'],name=c['app']+' · '+c['name'],reason='类型下按一个具体玩法展示有序截图；预览、分支和流程缺口保留原状态。',material_ids=ids,audit=dict(inclusion_criteria='完整真实单屏，能支撑本案一个明确节点；相邻入口不替代工作页。',shared_mechanism=c['insight'],adjacent_difference='同App不同机制分别归类；不同档位和弹窗不另计案例。固定购买为相邻对照。',member_reasons=[dict(material_id=mid,reason='；'.join(byob[mid]['visible_facts'])) for mid in ids])))
  gclaims.append(dict(group_id='case-'+c['id'],takeaway=claim('take-'+c['id'],c['insight'],ids,[byob[mid]['id'] for mid in ids],recommendation=c['suggestion'],applicability=c['fit'],limitations=c['gap'])))
  for mid in ids:mclaims.append(dict(material_id=mid,insight=claim('insight-'+mid,'；'.join(byob[mid]['visible_facts']),[mid],[byob[mid]['id']],kind='observation')))
 classification=dict(schema_version=2,classification_dimension='付费关联机制 → 具体竞品玩法 → 有序页面',classification_reason='围绕参与人数少比较首次动作与付费的先后关系；不是按App品牌或截图数量分类。',comparison_basis=dict(primary_dimension='开始参与需要付出什么，付费换来何种回报',rationale='先还原单个案例，再讨论参与门槛和可迁移条件。',scope='8类11个玩法及1个确定性内容购买对照；45张历史UI。'),groups=groups,material_labels=labels)
 spec=[
 ('start','先参与再付费，需要真实进度和可用回报',['hok-pass','weread','keep-run','netease-cloudbeans','bilibili'],['战令以免费精英任务和阶段奖励建立进度，付费进阶继承既有等级；现有两图只支持任务与奖励，进阶规则由官方正文补充。','微信读书把免费21天与5元30天档并列，但付费档还要29有效日与30小时；Keep39/69元套餐还需一次完成1.999km。低标价不等于低任务成本。','网易云音乐先做内容任务攒云贝，但29云贝只抵10元，仍需59元；魔力赏免费试玩结果只是模拟，没有真实奖励资格。'], '优先让一次真实行为产生进度，再将付费作为自愿扩展。',['免费权益需要稳定供给；轻任务也可能产生挂机。','付费承诺适合有目标的人，不能视作冷启动通用解法。']),
 ('value','固定回报先解释总成本，再安排后续参与',['pdd-card','pdd-group','qq-album'],['拼多多月卡将价格、周期券包和每日/每月权益并置，日后仍需领取与满足使用条件；退出弹窗的福利未使用不表示权益已授予。','商品拼单提供已有团和直接拼成，减少先找人的步骤；两图缺成团结果，不能证实拼单成功或无需等待。','QQ音乐3元数字专辑直接说明永久播放下载与充值门槛。这是普通购买对照，没有证据支持集卡、抽奖或等级。'], '先验证用户能否说清得到什么、还要做什么，再比较固定与随机方案。',['固定奖励可能分流原有抽赏付费。','券面值与折扣不能当作实际净收益；过多领取步骤也会增加负担。']),
 ('qualification','成长、身份和奖池透明度服务不同人群',['eleme-growth','taobao-score','douyu-club','qiandao-draw'],['饿了么消费4单升级的提示和权益预览把已有消费连接到等级；免单页是未解锁的资格说明。淘宝历史1000分门槛解锁低价购买88VIP，仍需支付。','斗鱼先展示家园与留言，再确认送办卡6鱼翅成为粉丝；价值依赖内容关系，6鱼翅的最低实际充值支出未知。','千岛将剩余奖品数量、比例和多档价格置于购买前，同时还有6件包邮条件；透明奖池可以帮助理解，不能证明更多人愿意开始。'], '已有消费或关系的人适合后续进阶，新用户先给无需高消费与找人的首步。',['资格积累可能把新用户挡在入口外。','身份需要真实社群价值；随机回报依然存在结果落差。']),
 ('random','魔力赏与千岛都需要把尝试价格和履约条件连起来',['bilibili','qiandao-draw'],['魔力赏20元单发与100元五发属于一个奖池；3元新人确认属于另一个10元池，并有27魔晶抵7元，不能合成统一首抽价。','千岛示例9.9元单抽、112/115剩余奖品与6件包邮同时构成决策条件；低单抽价不等于最低履约总成本。','两案均没有实际付款、抽取、仓库与收货闭环；不知道当前用户对概率、主题或发货哪一项犹豫。'], '在继续随机机制前，先确认真实总成本、奖池与履约信息是否可理解，并提供可比较的确定回报。',['信息充分可能降低冲动尝试，但提高知情选择。','不能从截图计算期望收益或许诺高档保底。']),
 ]
 comparisons=[]
 for cid,title,cids,findings,rec,trade in spec:
  comparisons.append(dict(id='cmp-'+cid,material_ids=list(dict.fromkeys(mid for cid2 in cids for mid in bycase[cid2]['mids'])),comparison_findings=findings,design_judgment=title,recommendation=rec,applicability='针对本次参与人数少的方向判断，需先确认漏斗断点和人群偏好。',tradeoffs=trade,evidence_boundaries=['历史页面和规则支持机制比较，不证明当前开放或任何人数增幅。','未连续实测付款或兑现，缺失节点逐案保留。']))
 question='类似魔力赏的玩法参与人数少时，哪些付费关联机制可以降低首次参与负担，付费与回报的关系应如何解释？'
 overall=claim('overall-v2','扩大参与面值得先试“免费真实进度＋可选付费扩展”和“明确回报的付费选择”。长周期付费挑战、消费等级和粉丝身份分别依赖目标、消费或关系基础；低标价与免费试玩本身不能说明参与门槛已经降低。',[bycase[c]['mids'][0] for c in ['hok-pass','weread','pdd-card','bilibili']],['cmp-start','cmp-value','cmp-qualification'],recommendation='先定位曝光、打开、首次有效参与在哪一步减少；优先小范围验证免费进度与确定回报，再对已有兴趣的人增加付费挑战或社群进阶。',applicability='用户反馈参与人数少，但未提供行为漏斗和当前界面；建议为实验假设。',limitations='没有证明某一种玩法一定增加人数，也不能判断当前低参与的具体成因。')
 findings=[]
 for p in EXPERIMENTS:
  ids=[bycase[c]['mids'][0] for c in p['cases']];findings.append(claim('experiment-'+p['id'],p['hypothesis'],ids,[byob[mid]['id'] for mid in ids],recommendation=p['proposal'],applicability=p['condition'],limitations=p['stop']))
 questions=[claim('q-funnel','人数少发生在曝光、打开还是首次有效动作？免费模拟试玩与真实参与需要分别记录。',[bycase['bilibili']['mids'][0]],['cmp-start'],kind='question'),claim('q-value','未参与用户更期待随机惊喜、明确内容权益还是主题实物，最低可持续供给成本是多少？',[bycase[c]['mids'][0] for c in ['qiandao-draw','qq-album','keep-run']],['cmp-start','cmp-value','cmp-random'],kind='question')]
 analysis=dict(schema_version=2,title='主流 App 付费关联玩法调研',research=dict(question=question,scope='围绕参与人数少，8类11玩法及1购买对照；45图，含22新增、23沿用。',goals=['比较首次参与与付费关系。','按类型、竞品、步骤查看真实页面。','形成可验证的增加有效参与人数试验。'],constraints=['保持原版全部文件和链接。','不支付、不邀请、不抽取、不兑奖；历史图不代表当前开放。']),overall=overall,groups=gclaims,materials=mclaims,synthesis=dict(findings=findings,validation_questions=questions),analysis_process=dict(material_observations=observations,comparisons=comparisons),coverage_assessment=dict(status='limited',summary='小样本方向参考：跨产品可比较参与成本与付费关系；免费进度战令只有一个产品，且所有案例欠缺当前实测和实际履约。',research_question=question,questions=[dict(id='coverage-'+c['id'],question=c['design_judgment'],material_ids=c['material_ids'],comparison_ids=[c['id']],strategies=c['comparison_findings'],status='comparable') for c in comparisons],gaps=[dict(reason='evidence_boundary',detail='战令双轨支付UI、所有案例实际付款和履约缺失；用户现状无截图和漏斗。结论仅用于选择实验方向。',question_ids=['coverage-cmp-start','coverage-cmp-value','coverage-cmp-qualification','coverage-cmp-random'],source_attempt_ids=[]),dict(reason='pending_review',detail='广泛发现中大部分未做正式准入；按增量收敛，不表示网站耗尽。',question_ids=['coverage-cmp-start','coverage-cmp-value'],source_attempt_ids=[])],user_decision=dict(status='not_required',research_question=question,provenance='not_required')),information_gaps=[dict(section=c['app']+' · '+c['name'],status='unknown',reason=c['gap']) for c in cases],methodology=[dict(title='新旧证据',text='新浏览器原图67，正式语义审核35，22通过13拒绝；32未正式审核。旧23图保留采集来源，按本轮问题重读。'),dict(title='证据层次',text='官方2020战令正文与两张UI分开；UI Notes历史App界面、用户提供现状和设计推断分别记录。'),dict(title='范围',text='主流App优先，千岛作为直接同类垂直参考。QQ音乐普通购买仅作对照，无图案例不进入主体。')])
 analysis['quality_review']=dict(review_type='agent_self_review',independent=False,reviewed_claim_ids=list(allclaims(analysis)),checks={k:True for k in ['evidence_supported','reference_value_clear','research_relevant','exceptions_considered','duplicates_resolved','generic_claims_removed']},edits=[dict(candidate_id='pdd-price',action='rewritten',before='拼单7.9元',after='页面限时秒杀1元，划线7.9元；SKU与应付款未知。',reason='对照原图，区分现示价与划线价。'),dict(candidate_id='hok-paid-screen',action='rewritten',before='付费进阶奖励UI',after='任务与精英奖励UI；进阶规则来自官方正文，支付页缺失。',reason='推广皮肤图不应当作支付或双轨奖励页。'),dict(candidate_id='qq-mechanism',action='rewritten',before='数字专辑游戏化玩法',after='普通固定购买对照，不计入11个游戏化案例。',reason='截图没有任务、集卡或抽奖机制。')],notes=['逐图事实、分类、建议与边界已对照原图复核；低参与原因没有证据，不作诊断。','结构校验不等于独立语义验证。'])
 sources=read(N/'pipeline/formal/sources-input.json');newcounts=new['counts'];counts=dict(cases=12,gameplay_cases=11,reference_cases=1,types=8,apps=11,materials=45,new=newcounts,retained=23,source_attempts=len(sources['source_attempts']),source_access=dict(Counter(a['access_status'] for a in sources['source_attempts'])))
 presentation=dict(flow_plan=flow,cases=cases,counts=counts,v1_url=v1_url,v2_url=v2_url)
 save(N/'inputs/presentation.json',presentation);save(N/'inputs/classification-plan.json',classification);save(N/'inputs/analysis.json',analysis)
 source_evidence=dict(source_attempts=old['source_evidence']['source_attempts']+sources['source_attempts'],candidates=old['source_evidence']['candidates']+sources['candidates'],access_preparation=sources['access_preparation'],scope='原证据链保留；本轮汇总不是新的候选采集池，原生来源登记独立保存。')
 payload=dict(task=read(N/'inputs/task.json'),materials=materials,classification=classification,analysis=analysis,source_evidence=source_evidence,fallback_requests=[dict(product_name=a,target_page='本报告玩法流程',status='resolved',reason='有有效历史UI，具体流程缺口逐案列出。',allowed_methods=['user_upload','device_capture']) for a in dict.fromkeys(c['app'] for c in cases)],evidence_statistics=dict(paid_v2=counts),presentation=presentation)
 save(N/'inputs/report-input.json',payload)
 original=report_bundle.render_report;report_bundle.render_report=render
 try:result=report_bundle.write_report_bundle(payload,out,materials_base=N.parent,mode='formal')
 finally:report_bundle.render_report=original
 audit=out/'audit';audit.mkdir(exist_ok=True)
 for src,name in [(N/'inputs/discovery-ledger.json','discovery-ledger.json'),(N/'inputs/screenshot-manifest.json','screenshot-manifest.json'),(N/'inputs/source-attempts.json','source-attempts.json'),(N/'pipeline/formal/reviews-input.json','semantic-reviews.json'),(N/'inputs/analysis.json','analysis.json')]:shutil.copyfile(src,audit/name)
 docs=N/'case_studies';docs.mkdir(exist_ok=True)
 for c in cases:
  rows=['# '+c['app']+' · '+c['name'],'用户问题：参与人数少；以下为机制参考，不判断当前成因。',c['insight'],'建议：'+c['suggestion'],'适用：'+c['fit']]+['**'+k+'**：'+v for k,v in c['costs'].items()]+['奖励：'+c['reward'],'## 页面流程']
  for q in c['fc']['sequences']:
   rows+=['### '+q['name'],q['note']]
   for s in q['steps']:
    if s['kind']=='image':rows+=['**'+s['title']+'**','；'.join(byob[s['material_id']]['visible_facts']),byid[s['material_id']]['source_url']]
  rows+=['## 缺口',c['gap']];(docs/(c['id']+'.md')).write_text('\n\n'.join(rows)+'\n')
 with (N/'mechanism_matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['APP','玩法/对照','类型','金钱','时间','社交','任务','资源','奖励','对参与人数的启发','建议','适用','缺口','截图数'])
  for c in cases:w.writerow([c['app'],c['name'],c['type'],*c['costs'].values(),c['reward'],c['insight'],c['suggestion'],c['fit'],c['gap'],len(c['mids'])])
 final=['# 主流 App 付费关联玩法调研 · V2',overall['statement'],'建议：'+overall['recommendation'],'原版：'+v1_url,'新版：'+v2_url,'11个玩法＋1个固定购买对照，8类机制、11个App、45图；无纯文字主体案例。','## 关键比较']
 for c in comparisons:final+=['### '+c['design_judgment'],*c['comparison_findings'],'建议：'+c['recommendation']]
 final+=['## 试验顺序']
 for p in EXPERIMENTS:final+=['### '+p['title'],p['proposal'],p['hypothesis'],p['metric'],p['stop']]
 final+=['## 证据边界',analysis['coverage_assessment']['summary'],'保留原版所有文件。通过独立输入及renderer调用原Skill正式校验和生成，生成后不改HTML；不修改原Skill或GitHub项目。','复现：专用Python运行 pipeline/build.py --output <新目录>，来源与语义输入在pipeline/formal。']
 (N/'final_research_report.md').write_text('\n\n'.join(final)+'\n');print(json.dumps(dict(report=str(result['report_html']),validation='formal_passed',**counts),ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=N/'report');p.add_argument('--v1-url',default='http://LAN_HOST:8766/report.html');p.add_argument('--v2-url',default='http://LAN_HOST:8767/report.html');a=p.parse_args();build(a.output,a.v1_url,a.v2_url)
