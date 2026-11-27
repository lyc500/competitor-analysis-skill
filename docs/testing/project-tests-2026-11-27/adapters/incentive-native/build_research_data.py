"""Independent research adapter. Never changes the installed Skill or its contracts."""
import json, hashlib, csv
from pathlib import Path
from datetime import datetime, timezone

B=Path(__file__).resolve().parents[1]
P=B/'06_pipeline'
def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
NAMES={'bilibili':'哔哩哔哩','pinduoduo':'拼多多','weread':'微信读书'}
MAPS={
'bilibili':'''1089:750022211801609461 1091:483371909270398931 1092:520608854317027230 1093:482566462640619330 1094:881268437789666178 1095:612906260468250137 1099:044744575212813631 1104:008386327767056720 1105:558287203224389336 1106:373816669338334659 1121:302831147139378936 1227:059771636424155426 1228:964015667072776986 1230:081838126782108900 1234:634356481434559038 1235:508722966594257745 1241:293944935024325113 1254:986162733641072038 1255:173818894837482477 1269:348430659252600247 1469:391134502117873063''',
'pinduoduo':'''012:492914251857385619 131:583049131130581335 282:876886197204238797 283:875277303860229964 284:622888911699929080 285:406094294709603081 286:797563705961477866 288:774087008889227850 289:187056164958832073 290:311704194523499422 291:921020277691951269 292:492493630110493993 293:045886793723714069 294:632845549333901234 295:690092626568148337 296:925001606027655762 297:911951742808260045 298:245416292420449655 299:412367298233666615 300:365711545863697357 301:356030104204681845 302:945149524675047409 303:834954272710572697 304:981890612431727597 305:798619525880297813 306:698214956147140007 307:565878509073156925 310:568232940820084190 311:844373583091374065 314:068577951001721650 315:097263162617036114 317:452450798013431940 325:797936496292241267 596:551540436152132377 597:993081528122773656 718:009068320201755759 723:278523411570450814 006:647454375580474232 007:045657917099614900 065:097454461816003234 066:516048934283516848 276:029897497047000721 435:720222431438316981''',
'weread':'''065:445248173385047914 068:176890501859775086 127:115542132527037386 128:849997567733352933 131:586431577440163521 133:795335229727995738 134:402499958645257531 201:739283184047148864 202:129680249184770445 203:520580038593448021 385:447447739978206116 448:315572825503694503 450:030723210138472909 451:020301595859777300 452:743569123862978133 453:487581750808979205 454:598535996513003412 455:650572465404857355 456:722025158097314130 457:771870766463070861 458:587596153145856559 459:380736932762610201 460:546930266828678601 461:805707113026768139 467:456245823065192902 513:988328726635828561 514:874592733865136893 548:300703903486218456 569:912867928582562855'''}
# Selected only after reviewing actual original images. Free tiers remain explicitly bounded context.
# number: [role, stage, visible fact, evidence boundary, design implication]
OBS={
'bilibili':{
'1099':['activity_entry','before_action','欧气盲盒频道中有魔力赏入口、奖池卡片与签到领魔晶入口。','这是魔力赏上游频道，不能代表已进入奖池或领取奖励。','入口把收藏兴趣与活动奖励并置，可缩短从浏览到选池的路径。'],
'1091':['reward_pool','before_action','魔力赏奖池上方展示超神款；文案写保底必中、价值20–2555元，底栏单发20元、五发100元。','这是2023年11月单一奖池的标示；保底指有商品，未证明高档奖保底、真实成交价或中奖概率。','稀有商品先出现、价格操作固定底部，形成看奖品后立即参与的连续路径。'],
'1092':['reward_pool_lower','before_action','同一奖池下滑后出现隐藏款与卡片类商品；单抽和五抽操作仍固定底部。','滚动位置不同；不能凭卡片数量推算概率或把隐藏款等同高概率。','分级与长期可见的购买入口使较普通奖品也被包装在统一收藏语境中。'],
'1095':['free_trial_result','after_submission','试玩结果弹窗有卡片、恭喜获得、结果仅供参考；按钮以12.06元引导玩把真的。','这是免费试赏结果，绝非真实付费抽中、仓库入库或发货证明。静态图无法验证动效。','即时庆祝紧接付费行动，把模拟反馈转成交易动机；应清晰区分试玩与真实权益。'],
'1104':['new_user_pool','before_action','另一奖池标价10元，底栏显示新人首周专享及到手价3元。','不能与20元奖池合并计算；3元仅此账户与优惠状态，非全用户价。','把首单优惠贴在参与按钮上，可降低第一次付费的感知门槛。'],
'1105':['order_confirmation','before_action','下单浮层要求地址；27魔晶抵7元后应付3元；提示含预售、不支持回收、协议开关未开启。','提交订单前，付款未发生；不能把优惠当免费，也不能把所有奖池都视为可回收。','关键限制与实际支付同时出现，但资源折价与标价分离，用户需重新计算实际成本。'],
'1121':['rules_tutorial','before_action','理性消费倡议说明随机性；展示了解商品、试玩、获得商品、仓库发货四步，并宣称概率公布后固定。','App内规则说明页的历史快照，教程中的示意小图不是独立体验截图；没有本期具体概率表。','将随机消费和履约路径同屏解释有助于建立预期，仍需把具体概率放到决策位置。'],
'1255':['after_sales_rules','before_action','帮助页说明在订单详情申请售后，历史提示魔力赏暂不支持退货，仅退款通过后1–7工作日原路退回。','2023年历史帮助信息；不能替代2026协议，也不表示任意抽取都可无条件退款。','售后边界藏在帮助层，用户购买前可能难以预判退出成本。']},
'pinduoduo':{
'012':['activity_entry','before_action','首页快捷宫格有现金大转盘入口，图标用红色领字。','仅入口证据，不等于活动参与或提现。','收益式短标签在交易首页中形成明显的活动识别点。'],
'282':['withdrawal_conditions','in_progress','提现到微信页面列待提现25元、已获得25元、待获得25元；底部要求累满50元。','这是活动账户待提现页面，不是微信到账通知，25元不可据此认定已入零钱。','通知和支付样式容易增强到账感，剩余条件需要与金额一样醒目。'],
'283':['eligibility_prompt','before_action','现金大转盘初始页以平台优质用户称呼，提供购物过的确认选项与指示手。','界面称呼不是经研究验证的用户资格条件；不能推断确认后的个性化分配逻辑。','简单确认动作和专属感文案可降低开始操作的心理成本。'],
'288':['wheel_progress','in_progress','主界面已获得49.5元、待获得0.5元；剩余3次抽奖，约24小时后现金失效。','这是2026年9月特定活动账户快照；目标50元并非所有版本通用门槛。','大余额、小差额、中心抽奖和倒计时共同突出接近完成。'],
'290':['reward_feedback','after_submission','红包浮层展示0.4元与点击收下，背景仍是未完成余额。','入活动余额的奖励反馈，不是可独立提现0.4元；图片不能证明转盘旋转时长。','单步奖赏用放大和发光强化即时满足，可能遮蔽整体完成成本。'],
'293':['near_goal','in_progress','余额49.9元、待获得0.1元、5次抽奖；顶部祝你今天成功提现50元。','祝愿和余额都不是提现成功；无法从剩余0.1元计算剩余邀请人数。','剩余差额突出而总工作量不显式，用户容易把差额等同少量动作。'],
'303':['small_reward_feedback','after_submission','后续红包奖励为0.02元，背景余额49.96元。','仅证明该次小额奖励，不能拟合每次递减公式或中奖分布。','反馈包装与0.4元几乎相同，单位收益变小却保持相同庆祝强度。'],
'304':['conversion_gate','in_progress','提示20金马加兑换凭证，完成兑换流程后可换0.01元，按钮点击兑换。','浮层的20金马不是已经可提现的0.01元；兑换流程尚未完成。','临近目标改用新资源单位，会增加对最终剩余工作的理解负担。'],
'311':['conversion_progress','in_progress','已获得49.99元和9金马、尚差11金马，并提示之后还须完成5步兑换流程。','标题大号50元是目标；5步内容、最终成功条件和到账仍未见。','目标金额大于实际余额的呈现可能削弱用户对剩余条件的判断。'],
'314':['referral_prompt','before_action','分享任意1位好友可领取1次抽奖机会，底部为立即分享。','这是分享激励提示，未执行分享，未证明好友助力成功或固定人数可达标。','社交动作被兑换为继续参与的资源，形成抽奖机会耗尽后的续航入口。'],
'317':['unmet_progress','in_progress','余额49.99、19金马、尚差1金马，抽奖次数0，仍有分享去领奖与加速红包。','属于未达标进行中，非最终失败；金马不足和5步流程未完成，不能认定即将到账。','资源耗尽时把分享与领奖接近放置，将继续参与压力转向社交关系。']},
'weread':{
'065':['activity_entry','before_action','我的阅读页面有阅读挑战赛入口，宣传365天付费会员卡加500书币。','这是入口宣传上限，不证明所有挑战都给相同奖励；阅读统计空白不等于挑战失败。','把挑战放在阅读统计场景，可把用户对阅读不足的觉察转成目标选择。'],
'127':['tier_selection_free','before_action','阅读挑战赛列表的21天免费档要求21阅读日且10小时，奖励勋章，下面开始展示30天档。','免费档仅作同一玩法的选档上下文，不是付费报名、付费进度或会员奖励。','免费档先让用户理解双目标，再引向更高承诺档。'],
'128':['paid_challenge_offer','before_action','30天阅读挑战赛5元报名，要求29阅读日且30小时；达标得30天付费卡和30书币，即时得2天付费卡。底部写超过1分钟才计有效日、开启后已付费不可退。','2026年7月v10.2历史快照；年度档折叠，无法从本图确认其费用和时长。未支付未获奖。','双栏把投入与回报直接映射，但1分钟有效日与30小时总量需同时解释。'],
'133':['free_progress_paid_upsell','in_progress','21天免费挑战进行中1/21、已读0秒、还需10小时；下方仍可见30天付费挑战报名卡。','这是免费挑战进度，不能算付费挑战进行中；1/21不可视为已有1个有效阅读日。','进度摘要旁持续保留付费选项，产生升级路径，但可能引起目标混淆。']}}

task=json.loads((P/'task.json').read_text()); target=task['target_page']
attempts=[]
for app,term,count in [('bilibili','魔力赏',38),('pinduoduo','现金大转盘',43),('weread','阅读挑战',40),('alipay','碰碰街区',0)]:
    for mode in (['ocr','pin'] if app!='weread' else ['ocr']):
        empty=count==0 or mode=='pin'
        attempts.append({'id':app+'-'+mode,'source_type':'ui_database','source_provider':'UI Notes','entry_url':'https://uinotes.com/search?wd='+term+'&type='+mode,'query_mapping':{'raw_page_intent':target,'mapped_terms':[term],'source_taxonomy_terms':['OCR搜图','标签搜图']},'actual_query':term,'search_mode':'OCR搜图' if mode=='ocr' else '标签搜图','discovery_batch':1,'web_text_accessible':'unknown','browser_accessible':True,'browser_interactive':True,'content_available':not empty,'access_status':'empty' if empty else 'accessible','observed_scope':f'{count if mode=="ocr" else 0}条结果；'+('已滚动至已观察结果末端；所有目标产品候选均登记。' if not empty else '无匹配单屏。')+'数值来自实际会员会话；批次1为本次关键词完整搜索会话，不代表仅看首屏。','attempt_status':'exhausted' if empty else 'completed','failure_reason':''})
now=datetime.now(timezone.utc).isoformat()
# This is the access-evidence freeze time, not an invented precise time for earlier browser actions.
checks=[]
for a in attempts:
    checks.append({'id':'check-'+a['id'],'source_attempt_id':a['id'],'phase':'preflight','checked_at':now,'browser_session_id':'iab-3-tab-1','browser_session_kind':'agent_browser','browser_tab_id':'1','page_open':True,'search_usable':True,'filter_usable':True,'detail_usable':True if a['content_available'] else 'unknown','original_asset_usable':True if a['content_available'] else 'unknown','pagination_usable':True,'authentication_state':'authenticated','access_barrier':'none' if a['content_available'] else 'empty_results','visible_scope':a['observed_scope'],'coverage_impact':'none' if a['content_available'] else ('material' if a['id'].startswith('alipay') else 'minor'),'notes':'正式数据交接前的证据汇总登记时间；具体搜索、滚动、详情和原图下载已在同一IAB会话实际完成。会员升级后的原图可下载。早先短暂未登录显示不代表当前限制；不保存凭据。'})
source={'access_preparation':{'schema_version':1,'id':'access-handoff-20261112','research_scope':'指定四案例；会员会话真实原图交接；不扩展竞品','started_at':now,'completed_at':now,'relevant_source_attempt_ids':[a['id'] for a in attempts],'checks':checks,'decision':{'status':'not_required','prompted_at':'','decided_at':now,'restricted_source_attempt_ids':[],'summary':'用户已开通会员并明确要求重搜；实际会话搜索、详情、原图、滚动可用，无待处理认证限制。此批是已采集原图的正式交接，不伪造原生Playwright复用会员会话。'},'resume':{'status':'not_needed','checkpoint_candidate_ids':[],'completed_candidate_ids':[],'remaining_candidate_ids':[],'recheck_ids':[],'resumed_at':''}},'source_attempts':attempts,'candidates':[],'candidate_pool':[],'candidate_limit':{'max':50,'unit':'candidate_records','applies_to':'candidate_pool','ordering_basis':'目标角色与证据增量优先；93张原图是发现预览集合，23张通过完整语义审查。登记总量大于50时按原契约记录未入池ID；不是因满50停止。','truncated_candidate_ids':[]}}
ledger=[];captures=[];reviews=[]
def excluded_reason(app,n):
    if app=='bilibili':
        if n in ['1227','1228','1230']:return '空仓库/空权益，无法证明获奖或兑现，不纳入有效样本。'
        if n in ['1234','1235']:return '魔力战场相邻玩法，不属于本次魔力赏参与路径。'
        if n in ['1089','1241','1254','1269','1469']:return '普通商品/收藏/通用客服页面，主任务不对应目标玩法。'
        return '同路径重复或低增量信息；保留原图预览，不进入正式素材池。'
    if app=='weread':
        if n=='134':return '空挑战记录，不能误判为未达标或失败。'
        if n in ['201','202','203','448','569']:return '第三方个人主页/社区帖子，非目标挑战参与页面。'
        if int(n)>=450 and n!='548':return '勋章图库/免费21天成就展示，不证明付费承诺或付费领奖。'
        return '重复入口或免费挑战详情；已选清晰选档与进度上下文，避免当作付费流程。'
    if n in ['297']:return '他人提现榜单是活动展示，不是本账户到账，避免重复宣传。'
    if n in ['298']:return '暂无助力记录为空态，不能当作邀请成功或失败。'
    if n in ['276']:return '超级满减其他玩法，不纳入四案例。'
    if n in ['006','007','065','066','435','131','325','596','597','718','723']:return '入口重复/旧版本首页或通知拦截，已选同活动版本更清晰入口。'
    return '同路径奖励弹窗/进度重复或低增量；未作为独立有效样本计数。'

for app,mapping in MAPS.items():
    for rank,pair in enumerate(mapping.split(),1):
        n,pin=pair.split(':');cid=app+'-'+n;detail='https://uinotes.com/pin/'+pin
        asset='https://uinotes-img.oss-cn-shanghai.aliyuncs.com/image/origin-webp/'+pin+'.webp?v1'
        # The common URL pattern below is lossless normalization of the actual original URLs exported from browser DOM.
        f=B/'04_screenshots'/app/f'UI Notes - {NAMES[app]} App 截图 {n}.webp'
        if not f.exists():raise FileNotFoundError(f)
        version,date=('v7.54','2023-11') if app=='bilibili' else (('v6.85','2023-11') if app=='pinduoduo' and n in ['006','007','065','066','276','435'] else ('v8.25','2026-09') if app=='pinduoduo' else ('v10.2','2026-07'))
        o=OBS.get(app,{}).get(n);reason='逐张原图视觉审核通过。'+o[3] if o else excluded_reason(app,n)
        candidate={'id':cid,'source_attempt_id':app+'-ocr','product_name':NAMES[app],'target_page':target,'source_entry_url':'https://uinotes.com/search?wd='+{'bilibili':'魔力赏','pinduoduo':'现金大转盘','weread':'阅读挑战'}[app]+'&type=ocr','source_detail_url':detail,'source_asset_url':asset,'candidate_rank':rank,'candidate_status':'accepted' if o else 'rejected','disposition_reason':reason,'page_role':o[0] if o else 'excluded_context','interaction_stage':o[1] if o else 'unknown','render_state':'loaded','rank_basis':'目标产品在已观察结果中的顺序；非跨产品总排名'}
        source['candidates'].append(candidate)
        item={'id':cid,'product_name':NAMES[app],'case':app,'screen_number':n,'source_url':detail,'source_asset_url':asset,'source_provider':'UI Notes','source_version':version,'source_month':date,'target_platform':'iOS（状态栏与底部Home指示条视觉判断，非真机复验）','width':1170,'height':2532,'original_path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'candidate_status':candidate['candidate_status'],'reason':reason,'capture_method':'同一会员IAB会话详情页原图downloadMedia导出；非网页整站截图','retrieved_date':'2026-11-12','download_timestamp':datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat(),'source_timestamp_precision':'来源版本月份；文件时间是本地下载/保存时间，不是App截图拍摄时间'}
        if o:item.update(page_role=o[0],interaction_stage=o[1],visible_facts=[o[2]],evidence_boundaries=[o[3]],design_implication=o[4])
        ledger.append(item)
        if not o:source['candidate_limit']['truncated_candidate_ids'].append(cid);continue
        source['candidate_pool'].append(cid)
        cap={'id':'cap-'+cid,'source_candidate_id':cid,'source_attempt_id':app+'-ocr','product_name':NAMES[app],'target_page':target,'target_surface':'mobile_app','discovered_source_type':'ui_database','source_provider':'UI Notes','source_entry_url':candidate['source_entry_url'],'source_detail_url':detail,'source_asset_url':asset,'requested_url':detail,'final_url':detail,'page_title':f'{NAMES[app]} App 截图 {n} - UI Notes','captured_at':item['download_timestamp'],'capture_status':'captured','screenshot_path':str(f),'width':1170,'height':2532,'content_sha256':item['sha256'],'quality_status':'accepted','quality_reason':'原始1170×2532单张App屏幕，保留来源水印；核心文字原图可读。','failure_reason':'','browser_name':'ChatGPT in-app browser','browser_session_id':'iab-3-tab-1','browser_session_kind':'agent_browser','platform':'iOS','collection_handoff':'browser_original_asset_export'}
        captures.append(cap)
        reviews.append({'target_id':cap['id'],'target_kind':'browser_capture','semantic_status':'accepted','product_identity':'matched','target_page_match':'matched','target_surface_match':'matched','page_role':o[0],'interaction_stage':o[1],'render_state':'loaded','login_state':'unknown' if o[0] in ['reward_pool','reward_pool_lower','new_user_pool','rules_tutorial','activity_entry','after_sales_rules','tier_selection_free','paid_challenge_offer'] else 'logged_in','page_completeness':'complete','asset_kind':'ui_page','review_reason_codes':['product_identity','target_page','interaction_stage','render_state','login_state','surface','completeness','asset_kind','visual_quality','source_context'],'semantic_reason':f'产品：{NAMES[app]}，来源App详情与屏内玩法一致；路径：{o[0]}；交互阶段：{o[1]}；渲染：已加载；Surface：iOS App单屏；主体：完整屏幕视口（滚动内容可自然超出下缘）；类型：真实UI；可读性：原图关键文字可辨。观察：{o[2]}。边界：{o[3]}。历史版本{version}/{date}，会员网站登录状态不替代目标App登录状态。','review_source':'agent_visual_review'})
save(P/'sources.json',source);save(P/'captures.json',{'captures':captures,'handoff_note':'已实际浏览和下载原图；未宣称原生批量截图执行器生成这些App屏幕。'})
save(P/'semantic_reviews.json',{'reviews':reviews});save(B/'03_evidence/screenshot_manifest.json',ledger);save(P/'visual_observations.json',OBS)
with (B/'03_evidence/screenshot_index.csv').open('w',encoding='utf-8-sig',newline='') as out:
    w=csv.writer(out);w.writerow(['证据ID','APP','截图号','有效','角色','来源版本','来源月份','详情URL','本地文件','边界'])
    for r in ledger:w.writerow([r['id'],r['product_name'],r['screen_number'],r['candidate_status'],r.get('page_role','未纳入'),r['source_version'],r['source_month'],r['source_url'],r['original_path'],r['reason']])
print(json.dumps({'downloaded_originals':len(ledger),'formal_pool':len(captures),'by_product':{a:len(OBS[a]) for a in OBS},'excluded':len(ledger)-len(captures)},ensure_ascii=False))
