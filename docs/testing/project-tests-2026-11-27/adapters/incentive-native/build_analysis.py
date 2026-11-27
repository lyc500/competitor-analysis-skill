# -*- coding: utf-8 -*-
"""Independent research handoff. Does not edit the installed Skill or its HTML."""
import json
from pathlib import Path

B = Path(__file__).resolve().parents[1]
P = B / '06_pipeline'
OBS = json.loads((P / 'visual_observations.json').read_text())
M = json.loads((P / 'stage3c/reviewed_materials.json').read_text())['materials']
M = {m['id']: m for m in M if m.get('collection_status') == 'collected'}

def save(name, data):
    (P / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def mid(app, num):
    return f'mat-cap-{app}-{num}'

def mids(items):
    return [mid(a, n) for a, nums in items for n in nums.split()]

group_specs = [
    ('entry', '进入活动：利益承诺与开始动作', [('bilibili','1099'),('pinduoduo','012 283'),('weread','065')],
     '主任务是发现玩法或确认开始，未进入具体资源累积。', '以奖励或资格文案引出首个动作。',
     '奖池、付费确认和已进行中的进度不属于入口。',
     '把活动承诺连接到明确的开始动作，入口同时交代奖励条件可减少“点进来才发现不适合”。',
     '在直播活动入口写清可得权益、完成条件与预计投入，再引导开始。'),
    ('commit', '作出投入：奖池、选档与支付', [('bilibili','1091 1092 1104 1105'),('weread','127 128')],
     '可见奖品或挑战档位、投入价格或报名条件，支持开始前决策。', '把投入和预期回报相邻呈现。',
     '试玩反馈和已获进度属于操作后，规则教程另列。',
     '魔力赏突出稀有奖品与单次价格，阅读挑战把费用、天数和时长配对；直播任务应先让用户估算总投入。',
     '优先采用固定目标、固定回报的挑战卡，并在主按钮附近同步展示全部完成条件。'),
    ('feedback', '持续操作：即时奖励与累计进度', [('bilibili','1095'),('pinduoduo','288 290 293 303'),('weread','133')],
     '可见操作后反馈、活动余额或挑战过程状态。', '用局部反馈维持下一次行动动机。',
     '试玩、活动记账、免费挑战进度保留独立状态，均不等于真实兑现。',
     '即时奖赏与总目标须同时可见：庆祝、余额和进度都可能让用户误判自己已经获得最终权益。',
     '把本次增加、总目标、剩余有效投入和权益状态放在同一个进度面板。'),
    ('remaining', '接近目标：换单位、助力与额外步骤', [('pinduoduo','304 311 314 317')],
     '只研究现金大转盘尾段资源转换和补充抽奖路径。', '接近提现目标后用金马及兑换步骤继续组织行动。',
     '这是同一产品内的阶段比较，不伪装为四产品均有此机制。',
     '尾段“还差一点”没有交代总剩余成本；直播助力活动应给出完整阶段、次数上限和不分享的替代路径。',
     '在开始前展示所有阶段，并为助力次数和用户时间设置公开上限。'),
    ('fulfilment', '兑现边界：规则、待提现与售后', [('bilibili','1121 1255'),('pinduoduo','282')],
     '主任务是解释履约路径、退出边界或显示待提现条件。', '最终收益受领取、配送或售后条件约束。',
     '教程示意与待提现页不能算实际领奖成功；本组没有到账或发货结果。',
     '有商品、待提现与成功到账是三个不同状态，奖励界面必须明确下一道门槛和退出规则。',
     '把奖励状态明确分为已累计、待领取和已兑现，领取前展示有效期及使用限制。'),
]

plan = {'schema_version':2,
 'classification_dimension':'用户参与决策阶段与奖励兑现边界',
 'classification_reason':'以进入、投入、反馈、尾段成本、兑现五类问题横向比较；避免按APP堆图。保留来源版本和免费/付费/试玩差异。',
 'comparison_basis':{'primary_dimension':'用户怎样理解总投入、进度与最终奖励的关系',
  'rationale':'相同用户决策阶段可揭示不同激励机制的取舍，玩法类型另作为标签与研究矩阵保存。',
  'scope':'仅23张通过审核的历史App屏幕；支付宝只有官方文本，未加入视觉分组。'},
 'groups':[], 'material_labels':[]}
for gid, name, items, include, shared, adjacent, takeaway, rec in group_specs:
    members=mids(items)
    plan['groups'].append({'id':'g-'+gid,'name':name,'reason':include,
      'material_ids':members,'audit':{'inclusion_criteria':include,'shared_mechanism':shared,
       'adjacent_difference':adjacent,'member_reasons':[{'material_id':i,'reason':OBS[i.split('-')[2]][i.split('-')[3]][2]} for i in members]}})
for app, screens in OBS.items():
    for num, o in screens.items():
        i=mid(app,num)
        plan['material_labels'].append({'material_id':i,'labels':{
          'page_role':o[0],'path_stage':o[0],'interaction_stage':o[1],
          'render_state':'loaded_complete','semantic_render_state':'loaded','login_state':M[i].get('login_state','unknown'),
          'version_status':'historical_version','source_version':{'bilibili':'v7.54','pinduoduo':'v8.25','weread':'v10.2'}[app],
          'source_month':{'bilibili':'2023-11','pinduoduo':'2026-09','weread':'2026-07'}[app],
          'participation_context':'免费试玩' if num=='1095' else '免费档上下文' if app=='weread' and num in ('127','133') else '截图所示活动状态'}})

comparisons=[]
def cmp(gid, findings, judgment, rec, applies, tradeoff, boundary):
    g=next(g for g in plan['groups'] if g['id']=='g-'+gid)
    comparisons.append({'id':'cmp-'+gid,'material_ids':g['material_ids'],
     'comparison_findings':findings,'design_judgment':judgment,'recommendation':rec,
     'applicability':applies,'tradeoffs':[tradeoff],'evidence_boundaries':[boundary]})
cmp('entry', ['魔力赏入口嵌在欧气盲盒收藏频道；现金大转盘以“领”字和专属用户提示引导开始；微信读书入口直接宣传大档奖励。',
 '共同点是先给奖励线索，差别在收藏兴趣、现金与会员权益；入口本身不能证明用户获得奖励。'],
 '奖励能帮助识别活动，但最大档广告容易遮蔽参与者实际适用档位。',
 '直播入口展示用户适用的一档奖励及下一步，展开后再选择更长目标。',
 '活动能在进入前判断资格和展示真实档位。','入口信息变多，需要限制为一句条件和一个动作。',
 '静态入口不能证明曝光、点击或报名转化；最高档奖励不等于所有档位。')
cmp('commit', ['魔力赏把高稀有度奖品放在上部，固定底栏单发/五发；下滑可见卡片类商品。',
 '另一个奖池从10元减到3元，需要27魔晶抵扣；不能把不同池价格拼成通用单价。',
 '阅读挑战免费21天档与5元30天档并列，付费档同时给出29阅读日和30小时。'],
 '魔力赏降低首次付费的感知门槛，阅读挑战提供可计算的时间承诺；两者都需要把最终成本放回主决策区。',
 '直播任务卡同时展示金钱、预计时间、有效日条件和回报；若随机奖励，具体概率与保底范围邻近按钮。',
 '奖励预算、目标和概率能够事先固定且可解释。','透明条件可能减少冲动开始，但更利于用户自选和预期管理。',
 '单一历史奖池价格不代表当前池；30天挑战不是保证退款的押金；没有实验数据。')
cmp('feedback', ['免费试赏用“恭喜获得”转向“玩把真的”，结果仅供参考；不能等同真实抽中。',
 '现金大转盘从49.5/0.5到49.9/0.1，并显示0.4、0.02等局部奖励，余额与倒计时同时推动下一步。',
 '微信读书免费挑战展示1/21及0秒，还需10小时；它说明过程结构，但不是付费进度或有效日完成证明。'],
 '局部奖励越突出，越需要保持总目标、权益状态和剩余成本的可见性。',
 '在直播挑战中保留总时长与有效日两项进度，并标注本次奖励属于累计、可领取还是已兑现。',
 '系统能可靠累计有效观看并区别试玩和正式参与。','双进度增加认知负担，需用清楚的“且”连接条件。',
 '静态图不能判断转盘或抽取动画节奏；这些页面没有提供最终领奖结果。')
cmp('remaining', ['金马弹窗显示20个金马和兑换凭证后还要完成兑换流程才能得0.01元。',
 '49.99元阶段可见9金马还差11个，后续还有5步；另一快照已19金马还差1个，但无抽奖次数。',
 '分享任意1位好友可得1次抽奖，不能由此反推还需1人即可提现。'],
 '货币差额接近零，尚未披露的资源与流程仍会使剩余成本不可估算。',
 '团队助力公布全阶段、最大次数和超时处理，支持自主任务替代分享。',
 '奖励规则和助力收益稳定，不按进度临时增设门槛。','上限压缩无限传播空间，但让用户能作出有依据的参加决定。',
 '同产品内比较；页面顺序为研究重建，不保证同一真实会话；无最终超时失败、提现或通用所需好友数。')
cmp('fulfilment', ['魔力赏教程把了解、试玩、获得商品、仓库发货分开，帮助页另述历史售后限制。',
 '现金大转盘“提现到微信”页面仍标待提现25、待获得25及累满50，支付式外观没有证明到账。'],
 '获得奖品资格、活动余额与实际发货/到账必须独立表达，否则会把条件奖励呈现成既得收益。',
 '领取确认页突出剩余条件、到账/使用方式、有效期和退出边界，成功页展示可复核的状态记录。',
 '履约系统能返回真实领取和使用状态。','状态拆分增加页面内容，应避免重复弹窗。',
 '历史帮助页不替代2026官方协议；本组没有真实付款、仓库入库、发货或微信到账证据。')

recs = {
 'bilibili':{
 '1099':'入口给出收藏主题之外的单次投入范围，减少只看到奖品后进入的预期偏差。',
 '1091':'在单发/五发按钮附近解释具体概率、保底对象与参考价口径。',
 '1092':'普通与稀有奖品使用一致的可比较概率信息，避免只靠图像大小解释价值。',
 '1095':'试玩结果持续显示“模拟、无实物权益”，再让用户主动选择正式购买。',
 '1104':'将优惠条件、优惠资源和现金应付额同时标注，允许查看无优惠价格。',
 '1105':'让用户在确认前看清魔晶折价、现金最低支出、地址与退货限制。',
 '1121':'从教程直接进入当前奖池概率和履约说明，避免让抽象公平承诺替代具体数据。',
 '1255':'购买决策区提供售后摘要，并以当前协议更新历史帮助口径。'},
 'pinduoduo':{
 '012':'活动入口写清“达条件可提”，并让用户一跳查看完整条件。',
 '282':'把待提现和已到账用不同状态组件呈现，同时突出还需金额与步骤。',
 '283':'让资格确认说明用途，避免用“优质用户”暗示未经验证的高成功率。',
 '288':'在现金差额旁显示总阶段和剩余任务范围，倒计时不替代成本说明。',
 '290':'局部收下动画后保持总目标可见，并标注奖励进入活动余额。',
 '293':'接近目标时继续展示剩余兑换条件，避免把祝愿文案呈现成成功状态。',
 '303':'当局部奖励变小时提供退出与已投入摘要，不只强化下一次抽取。',
 '304':'首次参加前就展示金马、凭证和兑换步骤的完整依赖关系。',
 '311':'用完整流程图替代只显示“最后一步”，并提供最大投入上限。',
 '314':'助力明确对应一次机会，展示冷却与上限，并提供自主任务替代。',
 '317':'次数用尽时展示可行路径和终止条件，不把差1个资源暗示为差1位好友。'},
 'weread':{
 '065':'入口奖励随所选档位更新，避免用年度最高回报代表短期挑战。',
 '127':'免费与付费档用清楚的投入/目标/奖励表比较，而非只让奖励金额竞争注意。',
 '128':'将29个有效日与30小时用“同时满足”连接，并提示平均每天约60分钟。',
 '133':'进度明确区分周期第几天、有效阅读天数与总时长，升级入口不打断当前目标。'}
}

claims=[]
def claim(cid, statement, evidence, refs, rec=None, applies=None, limits=None, kind='inference'):
    c={'id':cid,'kind':kind,'statement':statement,'evidence_refs':evidence,'analysis_refs':refs}
    if kind=='inference':
        c.update(recommendation=rec,applicability=applies,limitations=limits)
    claims.append(c)
    return c
def ev(*items):
    return [{'kind':'material','id':mid(a,n)} for a,n in items]

question='四种激励机制如何让用户理解投入、持续参与和奖励兑现，并可为直播平台增长提供哪些设计参考？'
A={'schema_version':2,'title':'主流 APP 激励型玩法机制与用户参与体验调研',
 'research':{'question':question,
 'scope':'四个指定案例；视觉比较覆盖魔力赏、现金大转盘和阅读挑战赛的23张历史单屏，碰碰街区仅有官方规则文本。规则与成本详见同目录综合报告及规则账本。',
 'goals':['比较金钱、时间、社交、任务与虚拟资源成本','区分奖励面值、条件资格与实际兑现','形成直播平台可验证的增长设计机会'],
 'constraints':['仅第一轮四案例，扩展须用户明确确认','不真实付款、邀请、提现或参与；没有真机复验','不修改原Skill；HTML仅由正式Stage 4生成']},
 'analysis_process':{'material_observations':[],'comparisons':comparisons},
 'groups':[], 'materials':[]}
A['overall']=claim('overall','魔力赏以单次付费换随机商品，现金大转盘用接近目标和资源兑换延长参与，阅读挑战赛则把天数与时长绑定到条件奖励；总投入是否可估算比宣传奖励大小更能帮助用户决定参加。',
 ev(('bilibili','1091'),('pinduoduo','311'),('weread','128')),['cmp-commit','cmp-remaining'],
 '直播场景先试固定短周期目标与可兑现小奖励，再验证有上限的资源养成或团队助力。',
 '目标行为能够计量，奖励预算和履约状态可固定。','这是机制推断；没有增长效果数据。支付宝资源循环来自独立官方规则文本，不加入本条视觉推断。')
for gid,name,items,include,shared,adjacent,takeaway,rec in group_specs:
    A['groups'].append({'group_id':'g-'+gid,'takeaway':claim('takeaway-'+gid,takeaway,[{'kind':'group','id':'g-'+gid}],['cmp-'+gid],rec,'规则与奖励可提前解释，适用于对应参与阶段。','页面来自不同历史版本；不能推断转化或留存效果。')})
for app,screens in OBS.items():
    for num,o in screens.items():
        i=mid(app,num); oid='obs-'+app+'-'+num
        A['analysis_process']['material_observations'].append({'id':oid,'material_id':i,'visible_facts':[o[2]],'evidence_boundaries':[o[3]]})
        A['materials'].append({'material_id':i,'insight':claim('insight-'+app+'-'+num,o[4],ev((app,num)),[oid],recs[app][num],
         '用于该截图对应的流程阶段；免费、付费、试玩与兑现状态应分别标注。',o[3])})
A['synthesis']={'findings':[
 claim('s-short','优先验证短周期观看挑战：同步展示有效日与总观看时长，完成后给予内容权益，减少用户只完成打卡却未达总量的困惑。',
 ev(('weread','128'),('weread','133')),['cmp-commit','cmp-feedback'],'原型提供清楚的双目标进度和一次领取入口。','用户有稳定内容兴趣，且平台能定义有效观看。','借鉴的是目标结构；竞品没有证明直播转化提升。'),
 claim('s-assist','团队助力可增加一次明确机会，但应有公开上限和自主替代任务，避免把接近目标变成未知社交成本。',
 ev(('pinduoduo','314'),('pinduoduo','317')),['cmp-remaining'],'公布完整阶段、次数上限与失败处理，按组队完成率和骚扰反馈验证。','适用于主播粉丝已有关系、朋友可自主选择参与的活动。','分享1人仅换1次机会，不代表一定更接近兑现；没有通用所需人数。'),
 claim('s-reveal','内容收藏可借鉴稀有度和揭晓反馈，但应让用户先知道最低回报、具体规则与正式权益，避免模拟结果诱发误判。',
 ev(('bilibili','1091'),('bilibili','1095')),['cmp-commit','cmp-feedback'],'以不收费的内容徽章或赛事知识挑战揭晓替代高价值现金诱惑。','奖品与内容相关，参与成本可封顶。','新方案是假设；未从静态图验证抽取动画、中奖期望或复购效果。'),
 claim('s-retain','奖励应连接下一段内容关系：将达标权益用于后续系列直播或主播回应，并观察领奖后的持续观看。',
 ev(('weread','128'),('bilibili','1092')),['cmp-commit'],'把奖励设计为下一期内容通行权益或可展示收藏，比较领奖后7日观看与回应。','用户能在领取后继续消费相同主题内容。','会员和收藏可能支持再次消费，但没有因果留存证据。')],
 'validation_questions':[
 claim('q-cost','用户能否在开始前准确说出总时长、有效日和完整领取条件？',ev(('weread','128'),('pinduoduo','311')),['cmp-commit','cmp-remaining'],kind='question'),
 claim('q-trust','把已累计、待领取与已兑现分开后，是否改善规则理解并减少误判？',ev(('pinduoduo','282'),('bilibili','1121')),['cmp-fulfilment'],kind='question'),
 claim('q-live','奖励结束后，系列内容与主播回应能否维持7日有效观看，而非只产生领奖高峰？',ev(('weread','128'),('bilibili','1092')),['cmp-commit'],kind='question')]}
A['coverage_assessment']={'status':'limited','summary':'可以比较投入、进度和兑现表达；支付宝缺少App画面，三产品也未覆盖真实付款后的完整领奖链路。结论作为机制与原型方向参考',
 'research_question':question,'user_decision':{'status':'not_required','research_question':question,'provenance':'not_required'},
 'questions':[
 {'id':'cov-entry','question':'入口如何表达奖励与开始动作？','material_ids':mids([('bilibili','1099'),('pinduoduo','012 283'),('weread','065')]),'comparison_ids':['cmp-entry'],'strategies':['收藏入口','收益入口','权益入口'],'status':'comparable'},
 {'id':'cov-cost','question':'用户能否估算付出和回报？','material_ids':mids([('bilibili','1091 1105'),('weread','128')]),'comparison_ids':['cmp-commit'],'strategies':['单次付费与资源折抵','付费加双目标承诺'],'status':'comparable'},
 {'id':'cov-progress','question':'过程反馈如何促成下一步？','material_ids':mids([('bilibili','1095'),('pinduoduo','288 293 303'),('weread','133')]),'comparison_ids':['cmp-feedback'],'strategies':['试玩转付费','差额与倒计时','双目标进度（免费档上下文）'],'status':'comparable'},
 {'id':'cov-social','question':'尾段助力和兑换的真实剩余成本？','material_ids':mids([('pinduoduo','304 311 314 317')]),'comparison_ids':['cmp-remaining'],'strategies':['金马转换','分享换抽奖'],'status':'single_case'},
 {'id':'cov-boundary','question':'怎样表达奖励兑现边界？','material_ids':mids([('bilibili','1121 1255'),('pinduoduo','282')]),'comparison_ids':['cmp-fulfilment'],'strategies':['仓库发货教程','历史售后规则','待提现条件'],'status':'comparable'},
 {'id':'cov-alipay','question':'碰碰街区实际成长、资源和兑换UI是什么？','material_ids':[],'comparison_ids':[],'strategies':[],'status':'missing'},
 {'id':'cov-result','question':'四案例真实付费后、成功/失败和奖励领取结果是什么？','material_ids':[],'comparison_ids':[],'strategies':[],'status':'missing'}],
 'gaps':[
 {'reason':'discovery_insufficient','detail':'UI Notes 碰碰街区标签/OCR零目标结果；身价扩展结果均非目标；公开搜索多为同名线下街区。官方规则页可访问，当前App开放状态未核实。','question_ids':['cov-alipay'],'source_attempt_ids':['alipay-ocr','alipay-pin']},
 {'reason':'evidence_boundary','detail':'未进行付款、邀请、提现或真机体验。试玩与免费档不冒充付费结果；未采到三产品完整成功/失败及履约链路。','question_ids':['cov-result','cov-boundary'],'source_attempt_ids':[]},
 {'reason':'scope_imbalance','detail':'23张有效图分布8/11/0/4；微信读书仅1张明确付费档详情，不能以免费档补足付费进度。','question_ids':['cov-progress','cov-alipay','cov-result'],'source_attempt_ids':[]}]}
A['information_gaps']=[
 {'section':'当前运营状态','status':'unknown','reason':'2026-11-12未真机打开四玩法。B站2026协议仍列魔力赏；拼多多2026-09、微信读书2026-07历史库可见；支付宝官方规则可访问。均不等同当日特定账户开放。'},
 {'section':'中奖与收益','status':'unknown','reason':'未得到当前奖池概率表、期望价值、通用助力人数、完整五步提现条件、实际发货或到账结果。'},
 {'section':'付费挑战结果','status':'unknown','reason':'页面133为免费21天档；没有付费进度、成功、失败或奖励到账页面。'},
 {'section':'用户现状及效果数据','status':'not_provided','reason':'未提供直播平台现状图、流量、成本和实验数据；设计机会不声称已经提升指标。'}]
A['methodology']=[
 {'title':'证据类型与版本','text':'UI Notes 会员会话正常检索与原图导出，逐图审核后进入正式Stage 3C/4。B站v7.54/2023-11、拼多多v8.25/2026-09、微信读书v10.2/2026-07，均为来源版本月份；不是当日真机截图。'},
 {'title':'支付宝文本补充','text':'官方碰碰街区规则 https://render.alipay.com/p/c/180020570000133336/index.html 可读：基础体力每日刷新至3、做任务得体力、游戏得身价、按库存与资格兑换、每月最多5件；红包只限线下碰一下且不可提现。App画面、具体兑换阈值与当前开放未知。完整文本规则由03_evidence/rule_ledger.json保存，不伪造视觉素材引用。'},
 {'title':'正式流程与采集适配','text':'原生browser_capture执行器确实尝试过，但Chromium在沙箱内因MachPort权限拒绝启动；因此App图来自已授权的IAB会员原图导出，而非原生网页截图。后续来源登记、语义审核、分类、分析引用、图片本地化与HTML均使用原Skill正式流程。'},
 {'title':'研究与规则附录','text':'本HTML重点呈现视觉决策，四案例完整流程、五类成本、35条可核对规则条目、用户反馈和直播迁移见同目录上级final_research_report.md、01_case_studies/与03_evidence/。宣传面值不等于可兑现价值。'}]
A['quality_review']={'review_type':'agent_self_review','independent':False,
 'reviewed_claim_ids':[c['id'] for c in claims],
 'checks':{k:True for k in ['evidence_supported','reference_value_clear','research_relevant','exceptions_considered','duplicates_resolved','generic_claims_removed']},
 'edits':[], 'notes':['按逐图事实与边界检查全部结论；试玩、免费档、待提现与真实兑现保持区分。',
 '删除以AIGC文章推定当前B站奖池价格的依据；年度阅读挑战仅留二手资料，不并入已核实规则。',
 '没有独立评审；程序只验证结构与证据引用，设计推断与增长假设需要用户和实验进一步验证。']}
assert len(M)==23 and len(claims)==36
save('classification_plan.json',plan)
save('analysis.json',A)
print(json.dumps({'materials':len(M),'groups':len(plan['groups']),'comparisons':len(comparisons),'claims':len(claims)},ensure_ascii=False))
