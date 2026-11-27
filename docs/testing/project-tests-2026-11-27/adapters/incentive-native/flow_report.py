# -*- coding: utf-8 -*-
"""Formal Skill validation + an independent, data-driven hierarchy renderer.

No installed Skill file is changed. The renderer is supplied before bundle
generation; generated HTML is never edited afterwards.
"""
import argparse
from copy import deepcopy
from html import escape
import json
from pathlib import Path
import sys

B=Path(__file__).resolve().parents[1]
P=B/'06_pipeline'
OUT=B/'05_visual_report'
SKILL=Path('${CODEX_HOME}/skills/competitor-analysis')
sys.path.insert(0,str(SKILL))
from competitor_analysis_skill import report_bundle
from competitor_analysis_skill.report_content import anchor, content_parts, source_tables
from competitor_analysis_skill.report import _link, _visible_badges

def read(p): return json.loads(p.read_text())
def write_json(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def material(app,n): return f'mat-cap-{app}-{n}'
def image_step(app,n,label,title,note=''):
    return {'id':app+'-'+n,'label':label,'title':title,'kind':'image','material_id':material(app,n),'note':note}
def gap_step(sid,label,title,note):
    return {'id':sid,'label':label,'title':title,'kind':'gap','note':note}
def rule_step(sid,label,title,refs,note):
    return {'id':sid,'label':label,'title':title,'kind':'rule','rule_ids':refs,'note':note}

def make_flow_plan():
    return {'schema_version':1,'hierarchy':['mechanism_type','competitor_case','ordered_flow_steps'],
     'presentation_decision':'用户要求：类型下列竞品，每个竞品用按步骤排列的多个真实页面串起玩法；跨竞品比较后置。',
     'sequence_boundary':'页面顺序为跨来源研究重建，不是连续实测会话。分支、免费/付费、不同奖池和缺图阶段显式分开。',
     'types':[
      {'id':'type-random','name':'类型一 · 付费随机奖励型','mechanism':'以单次付费获得随机商品；重点看奖池、参与成本、结果与履约。','cases':[
       {'id':'bilibili','group_id':'case-bilibili','title':'哔哩哔哩 · 魔力赏','sequences':[
        {'id':'bilibili-main','name':'参与主线','kind':'main','note':'从入口到选池与试玩；试玩是可选模拟路径，未证明真实付费抽取。','steps':[
         image_step('bilibili','1099','01','活动入口','欧气盲盒频道中的魔力赏入口。'),
         image_step('bilibili','1121','02','理解玩法与履约规则','四步教程与随机性说明；没有当前具体概率表。'),
         image_step('bilibili','1091','03','查看奖池与单抽/连抽价格','所示奖池单发20元、五发100元。'),
         image_step('bilibili','1092','04','继续浏览奖品分级','同一奖池下段，可见隐藏款与卡片类商品。'),
         image_step('bilibili','1095','05 · 可选','免费试玩结果 → 付费引导','只是一张模拟结果；未获得实物权益。')]},
        {'id':'bilibili-purchase','name':'购买路径补充 · 另一奖池','kind':'branch','note':'以下为另一10元奖池的新人优惠与确认，不能接成20元奖池的连续下单记录。','steps':[
         image_step('bilibili','1104','B1','新人优惠奖池','该池标价10元，所示优惠到手3元。'),
         image_step('bilibili','1105','B2','支付前确认','27魔晶抵7元、现金3元；需地址，未提交付款。')]},
        {'id':'bilibili-exit','name':'结果、领取与退出','kind':'outcome','note':'最终结果和实际履约保留证据缺口。','steps':[
         gap_step('bilibili-result-gap','C1 · 缺图','正式抽取结果 → 仓库 → 发货','没有真实付费抽中、入库、发货或收货截图。'),
         image_step('bilibili','1255','C2','售后与退出规则','2023年历史帮助页，另以2026生效官方协议核对七天无理由边界。')]}]}]},
      {'id':'type-social','name':'类型二 · 社交裂变型','mechanism':'分享换参与机会，接近目标与资源兑换推动继续参与；重点看剩余成本。','cases':[
       {'id':'pinduoduo','group_id':'case-pinduoduo','title':'拼多多 · 现金大转盘','sequences':[
        {'id':'pinduoduo-main','name':'参与主线','kind':'main','note':'按理解条件、转盘、尾段兑换与助力重建阅读顺序；不声称来自同一次连续参与。','steps':[
         image_step('pinduoduo','012','01','活动入口'),
         image_step('pinduoduo','283','02','初始参与确认','“优质用户”是页面称呼，资格算法未知。'),
         image_step('pinduoduo','282','03','先看提现条件','待提现25元，仍需累计满50元；不是到账通知。'),
         image_step('pinduoduo','288','04','转盘与初始进度','49.5元、差0.5元、抽奖次数与倒计时。'),
         image_step('pinduoduo','290','05','本次奖励反馈','0.4元进入活动账面进度，不是独立可提现金。'),
         image_step('pinduoduo','293','06','继续接近目标','49.9元、差0.1元，仍未提现。'),
         image_step('pinduoduo','303','07','后续小额反馈','可见0.02元反馈，不能据此拟合递减公式。'),
         image_step('pinduoduo','304','08','切换资源与兑换条件','20金马加凭证，完成流程才可换0.01元。'),
         image_step('pinduoduo','311','09','金马进度与额外流程','49.99元、9金马，还差11个；后续有5步。'),
         image_step('pinduoduo','314','10','分享换一次抽奖','任意1位好友分享换1次机会，未实际发送。'),
         image_step('pinduoduo','317','11','次数耗尽仍未达标','19金马差1个、0次抽奖；属于进行中，非终局失败。'),
         gap_step('pinduoduo-outcome-gap','12 · 缺图','完整五步 → 真实到账 / 超时失败','没有完整五步、最终好友总数、本人到账或终局失败证据。')]}]}]},
      {'id':'type-growth','name':'类型三 · 任务养成型','mechanism':'任务获取资源，消耗资源参与，累计成长值后兑换；本轮只确认规则层的资源循环。','cases':[
       {'id':'alipay','group_id':None,'title':'支付宝 · 碰碰街区','sequences':[
        {'id':'alipay-rules','name':'规则重建流程 · 暂无 App 页面','kind':'rules','note':'以下均为官方规则文本节点，不是App截图或实际体验；当前App开放状态未核实。','steps':[
         rule_step('alipay-eligibility','01','入口与参与资格',['A05'],'实名、手机号与邀请资格；真实入口未知。'),
         rule_step('alipay-energy','02','领取 / 完成任务获得体力',['A01','A02','A03','A04'],'基础体力每日刷新到3；普通任务、邀请与一次性任务上限分别记录。'),
         rule_step('alipay-play','03','消耗体力 → 游戏得分 → 身价',['A06'],'没有单局成本、具体转换率和成长画面。'),
         rule_step('alipay-redeem','04','满足资格与库存后兑换',['A07','A08','A09','A10','A12'],'每月最多5件，扣除身价不退；具体奖品阈值未知。'),
         rule_step('alipay-fulfil','05','使用权益 / 实物发货',['A11','A13','A14'],'红包不可提现，仅线下碰一下；券按说明使用，实物需地址。')]}]}]},
      {'id':'type-commitment','name':'类型四 · 付费承诺型','mechanism':'先支付不可退费用，再持续完成目标，达标后领取内容权益。','cases':[
       {'id':'weread','group_id':'case-weread','title':'微信读书 · 阅读挑战赛','sequences':[
        {'id':'weread-main','name':'30天付费档主线','kind':'main','note':'本轮只有1张明确付费档详情；免费档仅用于选档对照或单独的过程参考。','steps':[
         image_step('weread','065','01','阅读挑战入口','入口最大档宣传不等于30天档奖励。'),
         image_step('weread','127','02 · 档位对照','查看免费档与付费档列表','此屏重点是21天免费档，不是付费报名成功。'),
         image_step('weread','128','03','30天付费档报名与规则','5元不可退；29有效阅读日且30小时；即时与达标奖励分开。'),
         gap_step('weread-progress-gap','04 · 缺图','付费挑战中的双目标进度','未取得付费挑战进行中页面。'),
         gap_step('weread-outcome-gap','05 · 缺图','达标 / 未达标 → 奖励领取','没有付费成功、失败、奖励到账或复购状态。')]},
        {'id':'weread-free-context','name':'免费档过程参考 · 独立分支','kind':'branch','note':'不能用免费21天档画面补成付费30天档的进度。','steps':[
         image_step('weread','133','B1 · 免费档','21天免费档进度与付费入口','1/21与0秒不等于已完成1个有效阅读日。')]}]}]}
     ]}

def validate_flow(plan,materials):
    by_id={m['id']:m for m in materials}; seen=[];case_ids=[];step_ids=[]
    for t in plan['types']:
        assert t['cases'], 'type must contain cases'
        for case in t['cases']:
            case_ids.append(case['id'])
            for seq in case['sequences']:
                for step in seq['steps']:
                    step_ids.append(step['id'])
                    assert step['kind'] in ('image','rule','gap')
                    if step['kind']=='image':
                        i=step['material_id'];assert i in by_id
                        assert i.startswith('mat-cap-'+case['id']+'-')
                        seen.append(i)
                    else: assert not step.get('material_id')
    assert len(case_ids)==len(set(case_ids))==4
    assert len(step_ids)==len(set(step_ids))
    assert len(seen)==len(set(seen))==23 and set(seen)==set(by_id)

CSS='''
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f5f6f8;color:#1e2936;font:15px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1440px;margin:auto;padding:36px 28px 70px}h1{font-size:29px;line-height:1.4;margin:0 0 15px}h2{font-size:25px;line-height:1.4;margin:0}h3{font-size:23px;margin:0}h4{font-size:17px;margin:0 0 5px}p{margin:8px 0}a{color:#285f86;overflow-wrap:anywhere}header{border-bottom:1px solid #d4dde7;padding-bottom:22px}nav{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 32px}nav a{border:1px solid #cdd6e1;border-radius:8px;padding:8px 13px;background:white;text-decoration:none}.type-section{margin:38px 0 50px;scroll-margin-top:20px}.type-heading{border-left:5px solid #375f88;padding:0 0 0 15px;margin-bottom:18px}.type-heading p{color:#5e6c7e}.case-block{background:#fff;border:1px solid #dce2ea;border-radius:13px;padding:23px;margin:0 0 24px;min-width:0;scroll-margin-top:20px}.case-meta{font-size:12px;color:#69798d;margin:4px 0 12px}.case-summary{max-width:1100px}.path-label{font-size:12px;color:#375f88;font-weight:700;letter-spacing:.03em}.case-costs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:16px 0 22px;padding:15px;background:#f4f7fa;border-radius:8px}.case-costs p{font-size:12px;margin:4px 0;color:#4e6076}.sequence{margin:25px 0 30px}.sequence-note{font-size:13px;color:#68778c;max-width:1050px;margin-bottom:16px}.sequence.branch{border-left:3px solid #bdccd9;padding-left:16px}.steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:26px 25px;list-style:none;padding:0;margin:0;align-items:start}.flow-step{position:relative;min-width:0}.flow-step:not(:last-child)::after{content:'→';position:absolute;right:-22px;top:78px;font-size:21px;color:#8c9daf}.flow-step:nth-child(4n)::after{display:none}.step-head{min-height:68px}.step-number{font-size:12px;font-weight:700;color:#406a92;display:block}.step-title{font-size:15px;line-height:1.45;margin:4px 0 9px}.gallery-card{border:1px solid #dce4ed;border-radius:9px;padding:10px;min-width:0;background:#fbfcfe}.card-badges{display:flex;gap:4px;flex-wrap:wrap;margin-bottom:9px}.status-chip{font-size:10px;line-height:1.6;padding:2px 5px;background:#edf1f6;border-radius:4px;color:#55687c}.critical{background:#f6eddd;color:#795c2e}.image-button{width:100%;border:0;padding:0;background:#ecf0f5;cursor:zoom-in;display:block;border-radius:5px}.asset-image{display:block;width:100%;height:auto;border-radius:5px}.step-note,.observation{font-size:12px;color:#53677d;line-height:1.65}.step-note{font-weight:600;margin:10px 0}.observation{margin:8px 0}.reader-recommendation,.card-recommendation{font-size:13px;color:#546b84}.analysis-claim{margin:12px 0}.claim-statement{font-weight:600}.gallery-card .claim-statement{font-size:12px;font-weight:500}.gallery-card .card-recommendation{display:none}.gallery-card details{font-size:12px;border-top:1px solid #e0e6ee;padding-top:8px}.gallery-card details p{overflow-wrap:anywhere}.gap-card,.rule-card{border:1px dashed #c7d0dc;border-radius:9px;padding:17px;background:#f7f9fc;font-size:13px;color:#576b82}.gap-card strong{color:#7b5f30}.rule-card{border-style:solid;background:#f1f6fb}.rule-card ul{padding-left:18px}.rule-card li{margin-bottom:10px}.rule-tag{font-size:11px;font-weight:600;color:#416787}.scope-note{font-size:12px;color:#69768a;border-left:3px solid #9baec2;padding-left:10px;margin:18px 0}.case-footer{border-top:1px solid #e4e9f0;padding-top:12px;font-size:13px;color:#65748a}.comparison{margin-top:42px;border-top:2px solid #cfd8e3;padding-top:28px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:12px;background:white;margin:16px 0}th,td{text-align:left;border:1px solid #dce3ec;padding:11px;vertical-align:top}th{background:#eef3f8}details{margin:14px 0}summary{cursor:pointer;font-weight:600}.audit{padding:18px;background:#fff;border:1px solid #dce4ed;border-radius:10px;font-size:13px}.evidence-ref,.claim-evidence{font-size:11px;overflow-wrap:anywhere;color:#73829a}dialog{border:0;border-radius:10px;padding:0;background:#14202c;max-width:95vw;max-height:95vh}dialog::backdrop{background:#000b}dialog img{display:block;max-width:92vw;max-height:90vh}dialog>button{position:absolute;right:8px;top:8px;border:0;border-radius:50%;width:34px;height:34px;font-size:23px;cursor:pointer}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #6795bc;outline-offset:3px}section,article,li{scroll-margin-top:18px}
@media(max-width:1100px){.steps{grid-template-columns:repeat(3,minmax(0,1fr))}.flow-step:nth-child(4n)::after{display:block}.flow-step:nth-child(3n)::after{display:none}.case-costs{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:800px){.steps{grid-template-columns:repeat(2,minmax(0,1fr))}.flow-step:nth-child(3n)::after{display:block}.flow-step:nth-child(2n)::after{display:none}.case-costs{grid-template-columns:repeat(2,minmax(0,1fr))}main{padding:28px 18px}.case-block{padding:18px}}
@media(max-width:540px){main{padding:23px 13px 50px}h1{font-size:25px}h2{font-size:22px}h3{font-size:20px}.case-block{padding:15px}.steps{grid-template-columns:minmax(0,1fr);gap:30px}.flow-step::after{display:none!important}.step-head{min-height:0}.step-title{font-size:17px}.case-costs{grid-template-columns:minmax(0,1fr);gap:7px}.sequence.branch{padding-left:10px}.type-section{margin:30px 0}.gallery-card{padding:10px}.table-wrap{max-width:100%}}
'''
JS='''
function showModal(image){const d=document.getElementById('viewer'),i=document.getElementById('viewer-image');i.src=image.src;i.alt=image.alt;d.showModal()}
document.addEventListener('click',e=>{const link=e.target.closest('[data-evidence-target]');if(!link)return;const target=document.getElementById(link.dataset.evidenceTarget);if(!target)return;let parent=target;while(parent){if(parent.tagName==='DETAILS')parent.open=true;parent=parent.parentElement}});
'''

def render_hierarchy(task,assets,classification,fallback_requests=None,evidence_statistics=None,analysis=None,generation=None,source_evidence=None):
    by_id={m['id']:m for m in assets}
    parts=content_parts(task,assets,classification,analysis,generation or {})
    label_map={x['material_id']:x['labels'] for x in classification['material_labels']}
    observations={x['material_id']:x for x in analysis['analysis_process']['material_observations']}
    cases={c['id']:c for c in read(P/'research_supplement.json')['cases']}
    ledger={r['id']:r for r in read(B/'03_evidence/rule_ledger.json')['rules']}
    plan=read(P/'flow_plan.json')
    body=[]
    def image_card(step):
        mid=step['material_id'];m=by_id[mid];labels=label_map[mid];ob=observations[mid]
        badges=''.join(f'<span class="status-chip{(" critical" if critical else "")}">{escape(text)}</span>' for text,critical in _visible_badges(m,labels))
        alt=m['product_name']+' · '+step['label']+' '+step['title']
        notes=f'<p class="step-note">{escape(step["note"])}</p>' if step['note'] else ''
        evidence=' · '.join(f'{k}: {m[k]}' for k in ['id','capture_id','source_candidate_id','source_attempt_id'] if m.get(k))
        details=(parts['material_details'].get(mid,'')+f'<p><strong>可见事实：</strong>{escape("；".join(ob["visible_facts"]))}</p>'
          +f'<p><strong>边界：</strong>{escape("；".join(ob["evidence_boundaries"]))}</p>'
          +f'<p>来源页面：{_link(m.get("source_url"))}</p><p>原图：{_link(m.get("source_asset_url"))}</p>'
          +f'<p>来源版本：{escape(labels["source_version"])} / {escape(labels["source_month"])}</p><p class="evidence-ref">{escape(evidence)}</p>')
        return (f'<article class="gallery-card" data-material-id="{escape(mid)}" id="{anchor("material",mid)}">'
          +f'<div class="card-badges">{badges}</div><button class="image-button" aria-label="放大查看 {escape(alt)}" onclick="showModal(this.querySelector(\'img\'))">'
          +f'<img class="asset-image" src="{escape(m["image_path"],quote=True)}" alt="{escape(alt)}"></button>'
          +notes+parts['materials'].get(mid,'')+f'<details><summary>页面证据与分析</summary>{details}</details></article>')
    for ti,t in enumerate(plan['types'],1):
        items=[]
        for case in t['cases']:
            c=cases[case['id']]
            cost=''.join(f'<div><strong>{escape(k)}</strong><p>{escape(v)}</p></div>' for k,v in c['costs'].items())
            sequences=[]
            for seq in case['sequences']:
                steps=[]
                for si,step in enumerate(seq['steps'],1):
                    if step['kind']=='image':card=image_card(step)
                    elif step['kind']=='gap':card=f'<div class="gap-card"><strong>证据缺口 · 没有截图</strong><p>{escape(step["note"])}</p></div>'
                    else:
                        clauses=''.join(f'<li><span class="rule-tag">{rid}</span> {escape(ledger[rid]["statement"])}</li>' for rid in step['rule_ids'])
                        card=f'<div class="rule-card"><strong>官方规则文本 · 非 App 截图</strong><ul>{clauses}</ul><p>{escape(step["note"])}</p><a href="https://render.alipay.com/p/c/180020570000133336/index.html" target="_blank" rel="noopener noreferrer">查看官方规则</a></div>'
                    steps.append(f'<li class="flow-step" data-step-id="{step["id"]}" data-step-kind="{step["kind"]}" data-step-order="{si}"><div class="step-head"><span class="step-number">{escape(step["label"])}</span><h5 class="step-title">{escape(step["title"])}</h5></div>{card}</li>')
                sequences.append(f'<section class="sequence {seq["kind"]}" data-sequence-id="{seq["id"]}"><h4>{escape(seq["name"])}</h4><p class="sequence-note">{escape(seq["note"])}</p><ol class="steps">{"".join(steps)}</ol></section>')
            gid=case['group_id'];group_anchor=f'<span id="{anchor("group",gid)}"></span>' if gid else ''
            items.append(f'<article class="case-block" data-case-id="{case["id"]}" id="case-{case["id"]}">{group_anchor}<p class="path-label">竞品案例</p><h3>{escape(case["title"])}</h3>'
              +f'<p class="case-meta">{escape(c["version"])}</p><p class="scope-note">{escape(c["status"])}</p>'+''.join(sequences)
              +f'<details><summary>玩法概括与参与成本</summary><p class="case-summary">{escape(c["mechanism"])}</p><div class="case-costs">{cost}</div></details>'
              +f'<div class="case-footer"><p><strong>兑现边界：</strong>{escape(c["reward"]["确定性"])} {escape(c["reward"]["领取/发货"])}</p><p><strong>仍缺：</strong>{escape(c["gaps"])}</p></div></article>')
        body.append(f'<section class="type-section" data-type-id="{t["id"]}" id="{t["id"]}"><div class="type-heading"><h2>{escape(t["name"])}</h2><p>{escape(t["mechanism"])}</p></div>{"".join(items)}</section>')
    nav='<nav aria-label="玩法类型导航">'+''.join(f'<a href="#{t["id"]}">{escape(t["name"])}</a>' for t in plan['types'])+'</nav>'
    comparisons=''.join(f'<details><summary>{escape(title)}</summary><p>{escape(c["design_judgment"])}</p><p><strong>建议：</strong>{escape(c["recommendation"])}</p><p>{escape("；".join(c["evidence_boundaries"]))}</p></details>' for title,c in zip(['入口承诺','用户投入','过程反馈','尾段与助力','兑现边界'],analysis['analysis_process']['comparisons']))
    table='<div class="table-wrap"><table><thead><tr><th>案例</th><th>投入</th><th>奖励确定性与兑现</th></tr></thead><tbody>'+''.join(f'<tr><th>{escape(c["app"])} · {escape(c["name"])}</th><td>{escape(c["costs"]["金钱"])} {escape(c["costs"]["时间"])}</td><td>{escape(c["reward"]["确定性"])}</td></tr>' for c in cases.values())+'</tbody></table></div>'
    audit=(f'<details class="audit"><summary>来源、证据与执行说明</summary><p>{escape(plan["sequence_boundary"])}</p><p>23张有效历史单屏，35条来源规则。Alipay没有App画面；微信读书免费档、B站不同奖池和试玩均独立标记。</p>'
      +'<p>生成方式：原Skill正式Stage 4执行分类/分析校验与素材本地化；本研究独立flow_plan和renderer提供三级结构，生成前接入，不改原Skill、不手改HTML。</p>'
      +source_tables(source_evidence)+'<h4>覆盖限制</h4>'+''.join(f'<p>{escape(g["detail"])}</p>' for g in analysis['coverage_assessment']['gaps'])+'</details>')
    return ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      +f'<title>{escape(parts["title"])}</title><style>{CSS}</style></head><body><main>'+parts['overview']+nav+''.join(body)
      +f'<section class="comparison" id="cross-case"><h2>四案例横向比较</h2><p>先读每个玩法的流程，再比较投入、参与动力与奖励边界。</p>{table}{comparisons}</section>'
      +parts['synthesis']+audit+'</main><dialog id="viewer"><button type="button" aria-label="关闭" onclick="document.getElementById(\'viewer\').close()">×</button><img id="viewer-image" alt=""></dialog>'
      +f'<script>{JS}</script></body></html>')

def build(output):
    ref=P/'phase1_reference';ref.mkdir(exist_ok=True)
    if not (ref/'report_data.json').exists():
        (ref/'report_data.json').write_bytes((OUT/'report_data.json').read_bytes())
        (OUT/'previous-step-comparison.html').write_bytes((OUT/'report.html').read_bytes())
    payload=read(ref/'report_data.json')
    flow=make_flow_plan();validate_flow(flow,payload['materials']);write_json(P/'flow_plan.json',flow)
    obs={x['material_id']:x for x in payload['analysis']['analysis_process']['material_observations']}
    label_map={x['material_id']:x['labels'] for x in payload['classification']['material_labels']}
    groups=[];labels=[];takeaways=[]
    for t in flow['types']:
        for c in t['cases']:
            step_images=[s for seq in c['sequences'] for s in seq['steps'] if s['kind']=='image']
            ids=[s['material_id'] for s in step_images]
            if not ids:continue
            groups.append({'id':c['group_id'],'name':c['title'],'reason':'同一具体玩法的全流程页面连续呈现；免费、不同奖池和缺口单独标记。','material_ids':ids,
             'audit':{'inclusion_criteria':'已审核为该案例的真实App页面。','shared_mechanism':t['mechanism'],'adjacent_difference':'其他案例的相同阶段不拆散合并；分支单独呈现。',
              'member_reasons':[{'material_id':i,'reason':'本案例流程节点；'+obs[i]['visible_facts'][0]} for i in ids]}})
            for s in step_images:
                lab=deepcopy(label_map[s['material_id']]);lab.update(mechanism_type=t['id'],case_id=c['id'],flow_step=s['label'])
                labels.append({'material_id':s['material_id'],'labels':lab})
            cdata=next(x for x in read(P/'research_supplement.json')['cases'] if x['id']==c['id'])
            takeaways.append({'group_id':c['group_id'],'takeaway':{'id':'takeaway-flow-'+c['id'],'kind':'inference','statement':cdata['mechanism'],
             'evidence_refs':[{'kind':'group','id':c['group_id']}],'analysis_refs':[obs[i]['id'] for i in ids],
             'recommendation':'按活动入口、参与、反馈和兑现顺序理解整个玩法，并将分支和证据缺口保留在同一案例中。',
             'applicability':'玩法模式研究，需要连续理解同一具体活动。','limitations':cdata['visual_limits']}})
    classification={'schema_version':2,'classification_dimension':'玩法类型 → 具体竞品案例 → 有序流程步骤',
     'classification_reason':'正式classification保留非空竞品案例组；独立flow_plan记录外层类型、案例归属、步骤和分支，支持同一类型容纳多个竞品。',
     'comparison_basis':{'primary_dimension':'先完整理解同一玩法，再按类型比较机制。','rationale':'用户明确要求以完整案例流程为基本阅读单元，跨产品阶段对比后置。','scope':'四种玩法类型、四个指定案例；三案例23图，支付宝规则文本流程。'},
     'groups':groups,'material_labels':labels}
    analysis=deepcopy(payload['analysis']);analysis['groups']=takeaways
    analysis['research']['scope']='四种玩法类型→四个具体案例→按步骤阅读。三案例23张历史App屏幕；支付宝仅官方规则流程。跨案例比较置于全部案例之后。'
    analysis['methodology'].append({'title':'用户反馈后的三级结构','text':'2026-11-12依据用户明确反馈重组展示。分类/分析校验与素材本地化沿用原Skill；独立flow_plan与生成前renderer扩展提供类型、案例和流程，不修改原文件或生成后HTML。'})
    def claims(x):
        if isinstance(x,dict):
            if 'kind' in x and 'evidence_refs' in x and 'analysis_refs' in x:yield x['id']
            for v in x.values():yield from claims(v)
        elif isinstance(x,list):
            for v in x:yield from claims(v)
    analysis['quality_review']['reviewed_claim_ids']=list(claims({k:v for k,v in analysis.items() if k!='quality_review'}))
    analysis['quality_review']['notes'].append('再次核对三级结构中的顺序：B站不同奖池分支、微信读书免费档分支、拼多多未完成状态与支付宝规则节点均未冒充连续实测或真实兑现。')
    payload.update(classification=classification,analysis=analysis,
      presentation={'renderer':'independent_hierarchical_flow_adapter','flow_plan':flow,'original_Skill_files_modified':False})
    write_json(P/'classification_flow_plan.json',classification);write_json(P/'analysis_flow.json',analysis)
    # Supply a renderer to the original formal bundle before any HTML is generated.
    # The original validation, asset copying and report snapshot writing execute intact.
    original_renderer=report_bundle.render_report
    report_bundle.render_report=render_hierarchy
    try:
        result=report_bundle.write_report_bundle(payload,output,materials_base=OUT,mode='formal')
    finally:report_bundle.render_report=original_renderer
    print(json.dumps({'report':str(result['report_html']),'types':len(flow['types']),'cases':sum(len(t['cases']) for t in flow['types']),
     'materials':len(payload['materials']),'formal_validation':'passed','renderer':'independent_hierarchical_flow_adapter'},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=OUT)
    args=parser.parse_args();build(args.output)
