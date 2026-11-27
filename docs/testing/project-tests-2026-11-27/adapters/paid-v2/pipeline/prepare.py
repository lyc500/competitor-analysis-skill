from pathlib import Path
from datetime import datetime,timezone
from copy import deepcopy
from collections import Counter
import hashlib,json,re,subprocess,sys
from PIL import Image
from case_content import NEW_CASES
N=Path(__file__).resolve().parents[1]; B=N.parent/'incentive-mechanics-research-2026-11'
sys.path.insert(0,'${CODEX_HOME}/skills/competitor-analysis')
from competitor_analysis_skill.task_contract import load_task
def read(p):return json.loads(p.read_text())
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

# Explicitly judged mismatches, distinct from merely redundant/not formally reviewed.
REJECT={
 '633395606858543429':'店铺关注推荐页，缺目标抽赏主体。',
 '844096748637531711':'谷圈商品列表，不是本案初音一番赏池。',
 '071808089879330437':'卡牌抽取分类，属于另一商品流程，不能拼入本案。',
 '142093418083489029':'拼小圈历史动态，不能当待成团或当前拼单结果。',
 '550554022714021285':'桌面小组件配置，不是拼单参与界面。',
 '797015457370291366':'订单商品清单浮层，不是付费省钱卡玩法。',
 '468494037016848984':'配送时间选择，不是省钱卡规则或参与。',
 '327553016242661235':'个人页仅提供上游入口，不能替代省钱卡工作页。',
 '283039018686562404':'直播预约与清屏引导，不是商品预约购买。',
 '008944748629687756':'小米直播间预约信息，不是商品预约购买流程。',
 '797776678037842538':'直播评论输入键盘，输入未完成；不是预约成功或付费结果。',
 'hok-186':'英雄/皮肤推广展示图，不能替代战令任务或购买操作页。',
 'hok-189':'进阶皮肤推广展示图，不能作为付费轨道或支付页面。',
}

def prepare():
 raw=read(N/'inputs/captures-browser.json');selected={s['pid']:(c,s) for c in NEW_CASES for s in c['screens']};apps=list(dict.fromkeys([c['app'] for c in NEW_CASES]+['哔哩哔哩','微信读书','Keep','网易云音乐','盒马','京东']))
 target='与付费相关玩法的入口、规则、参与、进度、确认与奖励流程；固定购买仅作明确标注的相邻对照'
 task=dict(raw_request='在原报告之外生成新版；用户现状：玩法类似哔哩哔哩魔力赏，参与人数少。优先主流App，更多付费关联案例，减少无图。保留类型→竞品→有序截图、左目录和局域网链接。',research_goal='比较首次参与门槛与付费关系，提出增加有效参与人数的可验证方向；保留原版用于比较。',target_page=target,target_surface='mobile_app',platforms=['iOS','Android'],regions=['中国大陆'],specified_products=['哔哩哔哩'],needs_clarification=False,task_status='ready',planning_strategy='mixed',assumptions=['page_role/path：明确纳入玩法入口、任务、规则、奖励预览、付费前确认；入口不替代工作页。普通购买仅作为固定回报对照，不冒充游戏化案例。','interaction_stage：按截图分别记录操作前、进行中与免费档分支；不拼成付费成功或兑现。','render_state：完整可读加载态；明确标注购买前退出弹窗和教程分支；排除输入未完成、壳层和营销海报。','历史UI、官方文本、用户提供现状和设计推断分别标注；不把资料库会员状态当作App登录状态。','用户授权新版优化；11个玩法加1个购买对照均有图，未以旧30数量凑无图案。千岛为直接同类垂直参考。','没有现状界面和行为数据，不推断低参与成因。'],competitors=[dict(product_name=a,region='中国大陆',product_type='付费关联玩法或相邻对照',platform='iOS / Android（逐图注明）',target_page=target,planning_source='user_specified' if a=='哔哩哔哩' else 'agent_planned',priority='high',reason='用户指定基线' if a=='哔哩哔哩' else '本轮实际发现并按可见证据筛选；不以知名度替代准入') for a in apps])
 task['competitors'].sort(key=lambda c:c['planning_source']!='user_specified')
 load_task(task);save(N/'inputs/task.json',task)
 attempts=[];discovered={};lookup={}
 for p in sorted((N/'discovery').glob('*.json')):
  d=read(p)
  if 'pins' not in d:continue
  aid='attempt-'+p.stem;lookup[aid]=d
  attempts.append(dict(id=aid,source_type='ui_database',source_provider='UI Notes',entry_url=d['url'],query_mapping=dict(raw_page_intent=target,mapped_terms=[str(d.get('query',p.stem))],source_taxonomy_terms=['App搜索','OCR搜索']),actual_query=str(d.get('query',p.stem)),search_mode=str(d.get('mode','ocr')),discovery_batch=1,web_text_accessible='unknown',browser_accessible=True,browser_interactive=True,content_available=bool(d['pins']),access_status='accessible' if d['pins'] else 'empty',observed_scope=f"保存所见{len(d['pins'])}个截图链接和{len(d.get('apps',[]))}个App入口，时间{d['checkedAt']}；DOM及滚动批次见discovery/{p.name}。为相关性主动收敛，不声称来源耗尽。",attempt_status='completed',failure_reason=''))
  for rank,x in enumerate(d['pins'],1):
   pid=x['url'].split('/')[-1];v=discovered.setdefault(pid,dict(id='v2-'+pid,url=x['url'],title=x.get('title') or '',discoveries=[]))
   v['discoveries'].append(dict(source_attempt_id=aid,rank=rank))
 official=read(N/'discovery/20-hok-official.json');aid='attempt-20-hok-official'
 attempts.append(dict(id=aid,source_type='public_web',source_provider='TapTap 王者荣耀官方资讯',entry_url=official['url'],query_mapping=dict(raw_page_intent='免费成长与付费进阶战令',mapped_terms=['荣耀战令','精英版','进阶版','任务'],source_taxonomy_terms=['官方资讯']),actual_query='王者荣耀 S20 官方更新公告 战令任务奖励',search_mode='public_official_article',discovery_batch=1,web_text_accessible=True,browser_accessible=True,browser_interactive=True,content_available=True,access_status='accessible',observed_scope='UI Notes王者荣耀App搜索为空后，公开官方资讯正文及图片可见；公告日期2020-07-08。只选任务与礼包详情两张真实UI，另两张推广展示拒绝。',attempt_status='completed',failure_reason=''))
 amap={a['id']:a for a in attempts};caps=[];reviews=[];candidates=[];manifest=[];labels={};obs=[]
 for x in raw:
  pid=x['id'];sel=selected.get(pid);app=sel[0]['app'] if sel else ('王者荣耀' if pid.startswith('hok-') else x['title'].split(' App 截图')[0]);aid=x['source_attempt_id'];a=amap[aid]
  discovered.setdefault(pid,dict(id='v2-'+pid,url=x['url'],title=x['title'],discoveries=[dict(source_attempt_id=aid,rank=1)]))
  state='accepted' if sel else 'rejected' if pid in REJECT else 'not_reviewed'
  reason='逐图审核纳入：'+sel[1]['fact'] if sel else REJECT.get(pid,'初筛为重复、相邻或增量较低；未进入正式逐图准入，不计有效素材。')
  v=discovered[pid];v.update(candidate_status=state,disposition_reason=reason)
  with Image.open(x['path']) as im:w,h=im.size
  manifest.append(dict(id=pid,title=x['title'],path=x['path'],sha256=hashlib.sha256(Path(x['path']).read_bytes()).hexdigest(),width=w,height=h,candidate_status=state,disposition_reason=reason,formal_review=state!='not_reviewed',captured_at=x['captured_at']))
  if state=='not_reviewed':continue
  sid='v2-'+pid;capid='cap-'+sid
  s=sel[1] if sel else dict(title='排除页',stage='before_action',fact=reason,boundary='不纳入报告有效单屏。')
  cand=dict(id=sid,source_attempt_id=aid,product_name=app,target_page=target,source_entry_url=a['entry_url'],source_detail_url=x['url'],source_asset_url=x['source_asset_url'],candidate_rank=next((z['rank'] for z in v['discoveries'] if z['source_attempt_id']==aid),1),candidate_status=state,disposition_reason=reason,page_role=s['title'],interaction_stage=s['stage'],render_state='loaded')
  candidates.append(cand)
  caps.append(dict(id=capid,source_candidate_id=sid,source_attempt_id=aid,product_name=app,target_page=target,target_surface='mobile_app',discovered_source_type=a['source_type'],source_provider=a['source_provider'],source_entry_url=a['entry_url'],source_detail_url=x['url'],source_asset_url=x['source_asset_url'],requested_url=x['url'],final_url=x['url'],page_title=x['title'],captured_at=x['captured_at'],capture_status='captured',screenshot_path=x['path'],width=w,height=h,content_sha256=manifest[-1]['sha256'],quality_status='accepted',quality_reason='原图可解码且文字可辨，相关性另由逐图语义判断。',failure_reason='',browser_name='ChatGPT in-app browser',browser_session_id='iab-3-tab-8' if pid.startswith('hok-') else 'iab-3-tab-7',browser_session_kind='agent_browser',platform='Android / iOS 未确认' if pid.startswith('hok-') else 'iOS（视觉判断）',collection_handoff='browser_original_asset_export'))
  reviews.append(dict(target_id=capid,target_kind='browser_capture',semantic_status=state,product_identity='matched',target_page_match='matched' if sel else 'mismatched',target_surface_match='matched',page_role=s['title'],interaction_stage=s['stage'],render_state='loaded',login_state='unknown',page_completeness='complete',asset_kind='marketing_image' if pid in ['hok-186','hok-189'] else 'ui_page',review_reason_codes=['product_identity','target_page','interaction_stage','render_state','login_state','surface','completeness','asset_kind','visual_quality','source_context'],semantic_reason=f"产品身份由来源与可见App界面对应：{app}；目标路径：{s['title']}；阶段：{s['stage']}；已加载，主体完整；移动App单屏，原比例保留；图片类型与目标是否匹配已分别记录，核心文字可读。可见事实：{s['fact']} 边界：{s['boundary']} {'官方2020历史UI插图，不是研究者游戏实测。' if pid.startswith('hok-') else '资料库会员认证与目标App登录状态分开，后者未知。'}",review_source='agent_visual_review'))
  if not sel:continue
  version=re.search(r'v\d+(?:\.\d+)+',x['snapshot']);month=re.search(r'link "(20\d\d)\s*年\s*(\d{1,2})\s*月"',x['snapshot']);mid='mat-'+capid
  labels[mid]=dict(page_role=s['title'],path_stage=s['title'],interaction_stage=s['stage'],render_state='loaded_complete',login_state='unknown',source_version='S20 官方公告' if pid.startswith('hok-') else version.group() if version else '未注明',source_month='2020-07' if pid.startswith('hok-') else f'{month[1]}-{int(month[2]):02d}' if month else '未注明',version_status='historical_version',case_id=sel[0]['id'],target_surface='mobile_app',evidence_origin='official_historical_ui' if pid.startswith('hok-') else 'ui_database_original_screen')
  obs.append(dict(id='obs-v2-'+pid,material_id=mid,visible_facts=[s['fact']],evidence_boundaries=[s['boundary']]))
 # Preserve every unique discovered screenshot and its query associations, including unreviewed.
 for pid,v in discovered.items():
  if 'candidate_status' not in v:v.update(candidate_status='not_reviewed',disposition_reason='已发现未下载或未正式审核；按目标与证据增量主动收敛，不计有效案例，非来源耗尽。')
 save(N/'inputs/discovery-ledger.json',list(discovered.values()));save(N/'inputs/screenshot-manifest.json',manifest);save(N/'inputs/source-attempts.json',attempts)
 # One actual pool of 35 acquisition candidates, below 50; 13 are later rejected semantically.
 pool={c['id'] for c in candidates};allc=deepcopy(candidates);registered=set(pool)
 for c in allc:
  c['candidate_status']='accepted';c['disposition_reason']='已进入采集/语义审核交接池；这不是素材准入通过。最终处置见semantic_reviews与discovery-ledger。 '+c['disposition_reason']
 for pid,v in discovered.items():
  if v['id'] in registered:continue
  a=amap[v['discoveries'][0]['source_attempt_id']]
  allc.append(dict(id=v['id'],source_attempt_id=a['id'],product_name=v['title'].split(' App 截图')[0] or '来源未标产品',target_page=target,source_entry_url=a['entry_url'],source_detail_url=v['url'],source_asset_url='',candidate_rank=v['discoveries'][0]['rank'],candidate_status='not_reviewed',disposition_reason=v['disposition_reason']))
 now=datetime.now(timezone.utc).isoformat();checks=[]
 for a in attempts:
  official_a=a['source_type']=='public_web';checks.append(dict(id='check-'+a['id'],source_attempt_id=a['id'],phase='preflight',checked_at=now,browser_session_id='iab-3-tab-8' if official_a else 'iab-3-tabs-5-7',browser_session_kind='agent_browser',browser_tab_id='8' if official_a else '5',page_open=True,search_usable=True,filter_usable='unknown' if official_a else True,detail_usable=True,original_asset_usable=True,pagination_usable='unknown' if official_a else True,authentication_state='anonymous' if official_a else 'authenticated',access_barrier='none',visible_scope=a['observed_scope'],coverage_impact='none',notes='实际浏览和原图导出后的交接汇总时点；非逐点击时间。原始checkedAt、captured_at及DOM另存。UI Notes会员下搜索/筛选/滚动/详情/完整原图已复查，无凭据存储。'))
 source=dict(access_preparation=dict(schema_version=1,id='access-paid-v2',research_scope=task['research_goal'],started_at=now,completed_at=now,relevant_source_attempt_ids=[a['id'] for a in attempts],checks=checks,decision=dict(status='not_required',prompted_at='',decided_at=now,restricted_source_attempt_ids=[],summary='已授权会员会话可用，公开官方正文可读；无需要用户处理的访问障碍。'),resume=dict(status='not_needed',checkpoint_candidate_ids=[],completed_candidate_ids=[],remaining_candidate_ids=[],recheck_ids=[],resumed_at='')),source_attempts=attempts,candidates=allc,candidate_pool=sorted(pool),candidate_limit=dict(max=50,unit='candidate_records',applies_to='candidate_pool',ordering_basis='按视觉证据增量选入22张有效页和13张明确排除页交接。其余完整发现保留not_reviewed；非来源耗尽。',truncated_candidate_ids=[]))
 source['candidate_limit'].update(ordering_basis='按目标与证据增量收敛到35条采集/语义审核候选池，其中22张最终通过、13张拒绝；发现超过50条，池外保留处置与截断登记。',truncated_candidate_ids=[c['id'] for c in allc if c['id'] not in pool])
 known={c['product_name'] for c in task['competitors']}
 for c in allc:
  if c['product_name'] in known:continue
  known.add(c['product_name']);task['competitors'].append(dict(product_name=c['product_name'],region='来源地区未核实',product_type='广泛查询发现、尚未审核的产品',platform='未核实',target_page=target,planning_source='agent_planned',priority='low',reason='保留全部发现记录；不表示该产品已纳入研究或通过准入'))
 load_task(task);save(N/'inputs/task.json',task)
 f=N/'pipeline/formal';save(f/'sources-input.json',source);save(f/'captures-input.json',dict(captures=caps,handoff_note='真实浏览器详情原图导出，无新增自动截图声明。'));save(f/'reviews-input.json',dict(reviews=reviews))
 cmd=['${CODEX_HOME}/skills/competitor-analysis/scripts/run','--task-file',str(N/'inputs/task.json'),'--sources-file',str(f/'sources-input.json'),'--captures-file',str(f/'captures-input.json'),'--semantic-reviews-file',str(f/'reviews-input.json'),'--output',str(f/'reviewed')]
 result=subprocess.run(cmd,capture_output=True,text=True);(f/'run.log').write_text(result.stdout+'\n'+result.stderr)
 if result.returncode:print(result.stdout,result.stderr);raise SystemExit(result.returncode)
 d=read(f/'reviewed/reviewed_materials.json');mats=[]
 for m in d['materials']:
  if m['collection_status']!='collected':continue
  m['image_path']=str((f/'reviewed'/m['image_path']).resolve());mats.append(m)
 assert len(mats)==len(selected)==22
 save(N/'inputs/new-materials.json',dict(materials=mats,labels=labels,observations=obs,counts=dict(downloaded=len(raw),formal_review=len(caps),semantic_accepted=len(mats),semantic_rejected=len(REJECT),not_formally_reviewed=len(raw)-len(caps),discovery=dict(Counter(v['candidate_status'] for v in discovered.values())))))
 print(json.dumps(dict(accepted=len(mats),rejected=len(REJECT),discovered=len(discovered),pool=len(pool)),ensure_ascii=False))
if __name__=='__main__':prepare()
