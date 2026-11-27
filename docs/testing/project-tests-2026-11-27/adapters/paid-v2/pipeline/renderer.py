from pathlib import Path
from html import escape as e
import json,sys
from toc import render_toc,CSS as TOC_CSS,JS as TOC_JS
from case_content import EXPERIMENTS
N=Path(__file__).resolve().parents[1];B=N.parent/'incentive-mechanics-research-2026-11'
sys.path.insert(0,str(B/'06_pipeline'))
from flow_report import CSS,JS
from competitor_analysis_skill.report_content import anchor,content_parts
def read(p):return json.loads(p.read_text())
def link(u,t):return f'<a href="{e(u,quote=True)}" target="_blank" rel="noopener noreferrer">{e(t)}</a>'
EXTRA='''
html{scroll-behavior:auto}.decision{margin:12px 0;padding:12px 15px;background:#f1f6fb;border-radius:8px;font-size:14px}.decision p{margin:5px 0}.version-compare{font-size:13px;margin:20px 0}.version-compare summary{color:#456680}.flow-note{font-size:13px;color:#68798b}.steps.landscape{grid-template-columns:1fr!important}.steps.landscape .flow-step{max-width:1050px}.steps.landscape .flow-step::after{display:none!important}.landscape img{width:100%}.landscape .step-head{min-height:0}.gallery-card .asset-image{height:auto}.step-note{font-weight:400}.experiment{padding:18px;border:1px solid #d4dfeb;background:white;border-radius:10px;margin:18px 0}.experiment h3{font-size:20px}.experiment p{font-size:14px}.comparison details{background:white;padding:12px 16px;border:1px solid #dae3ec;border-radius:8px}.case-footer p{margin:5px 0}.case-block>details{font-size:14px}.historical{font-size:11px;background:#eaf0f6;padding:2px 6px;border-radius:4px}.table-wrap table{min-width:650px}.reference-section .type-heading{border-color:#89939c}.audit table{table-layout:fixed}.audit td{overflow-wrap:anywhere}.page-proof{font-size:12px}.coverage-note{font-size:13px;color:#697c8e}.comparison h2{margin-bottom:15px}dialog img{width:auto;height:auto;object-fit:contain}dialog{overflow:auto}dialog img{max-height:none;max-width:90vw}dialog>button{position:sticky;top:8px;float:right;z-index:1}.audit a{margin-right:12px}.case-meta{overflow-wrap:anywhere}
'''
def render(task,assets,classification,fallback_requests=None,evidence_statistics=None,analysis=None,generation=None,source_evidence=None):
 data=read(N/'inputs/presentation.json');plan=data['flow_plan'];cases={c['id']:c for c in data['cases']};counts=data['counts'];byid={m['id']:m for m in assets};labels={r['material_id']:r['labels'] for r in classification['material_labels']};ob={r['material_id']:r for r in analysis['analysis_process']['material_observations']};parts=content_parts(task,assets,classification,analysis,generation or {})
 def card(s):
  m=byid[s['material_id']];l=labels[m['id']];o=ob[m['id']];alt=m['product_name']+' · '+s['title']
  detail=f'<p>可见事实：{e("；".join(o["visible_facts"]))}</p><p>边界：{e("；".join(o["evidence_boundaries"]))}</p><p>{link(m["source_url"],"来源详情")} {link(m.get("source_asset_url") or m["source_url"],"来源原图")}</p><p>版本：{e(l.get("source_version","未注明"))}；来源月份：{e(l.get("source_month","未注明"))}；采集：{e(m.get("captured_at","沿用原证据"))}</p><p class="evidence-ref">'+e(' · '.join(f'{k}: {m[k]}' for k in ['id','capture_id','source_candidate_id','source_attempt_id'] if m.get(k)))+'</p>'+parts['material_details'].get(m['id'],'')
  badge='官方历史UI' if l.get('evidence_origin')=='official_historical_ui' else '历史App单屏'
  return f'<article class="gallery-card" data-material-id="{m["id"]}" id="{anchor("material",m["id"])}"><span class="historical">{badge}</span><button type="button" class="image-button" aria-label="放大查看 {e(alt)}" onclick="showModal(this.querySelector(\'img\'))"><img class="asset-image" width="{m["width"]}" height="{m["height"]}" src="{e(m["image_path"],quote=True)}" alt="{e(alt)}"></button><p class="step-note">{e(o["visible_facts"][0])}</p><details><summary>页面依据与边界</summary>{detail}</details></article>'
 body=[]
 for ti,t in enumerate(plan['types'],1):
  blocks=[]
  for fc in t['cases']:
   c=cases[fc['id']];seq=[]
   for q in fc['sequences']:
    steps=[];island=False
    for k,s in enumerate(q['steps'],1):
     if s['kind']!='image':continue
     island=island or byid[s['material_id']]['width']>byid[s['material_id']]['height']
     steps.append(f'<li class="flow-step" data-step-order="{k}"><div class="step-head"><span class="step-number">{e(s.get("label",str(k)))}</span><h5 class="step-title">{e(s["title"])}</h5></div>{card(s)}</li>')
    if steps:seq.append(f'<section class="sequence {e(q.get("kind","main"))}"><h4>{e(q["name"])}</h4><p class="sequence-note">{e(q["note"])}</p><ol class="steps{(" landscape" if island else "")}">{"".join(steps)}</ol></section>')
   costs=''.join(f'<div class="cost-item"><strong>{e(k)}</strong><p>{e(v)}</p></div>' for k,v in c['costs'].items())
   versions='；'.join(dict.fromkeys(labels[mid].get('source_month','未注明')+' / '+labels[mid].get('source_version','未注明') for mid in c['mids']))
   rule=f'<p class="flow-note">官方规则说明：{e(c["official_rule"])}</p><p>{link(c["source"],"查看官方公告")}</p>' if c.get('official_rule') else ''
   blocks.append(f'<article class="case-block" id="case-{c["id"]}" data-case-id="{c["id"]}"><span id="{anchor("group","case-"+c["id"])}"></span><p class="path-label">{("付费购买对照 · 不计游戏化玩法" if c["type"]=="reference" else "具体玩法")}</p><h3>{e(fc["title"])}</h3><p class="case-meta">{e(versions)} · 当前开放与现价未实测</p><div class="decision"><p><strong>对参与人数的启发：</strong>{e(c["insight"])}</p><p><strong>借鉴建议（待验证）：</strong>{e(c["suggestion"])}</p></div>{"".join(seq)}{rule}<details><summary>投入、奖励与适用条件</summary><div class="case-costs">{costs}</div><p><strong>奖励与兑现：</strong>{e(c["reward"])}</p><p><strong>迁移条件：</strong>{e(c["fit"])}</p><p>以上机制与业务影响为设计推断，没有参与人数或付费效果数据。</p></details><div class="case-footer"><p><strong>流程缺口：</strong>{e(c["gap"])}</p></div></article>')
  title=('付费对照' if t['id']=='type-reference' else f'类型{ti}')+' · '+t['name']
  body.append(f'<section class="type-section{(" reference-section" if t["id"]=="type-reference" else "")}" id="{t["id"]}"><div class="type-heading"><h2>{e(title)}</h2><p>{e(t["mechanism"])}</p></div>{"".join(blocks)}</section>')
 version='<details class="version-compare"><summary>两版对照与研究范围</summary><p>'+link(data['v1_url'],'打开原版：30个激励玩法')+' · '+link(data['v2_url'],'新版独立链接')+'</p><p>原版：8类、30案例、21案有103图、9案仅资料。新版：8类付费关联机制、11个玩法＋1个固定购买对照、共45图；主体无纯文字案例。新增22图，复用原版23图，历史日期逐图保留。</p><p>新版以“参与人数少”为问题。优先主流App，千岛作为抽赏直接同类保留。研究路径是按来源重建，缺失节点保留缺口；历史价格不代表现价。</p><p>小样本方向参考。用户未提供现状截图、曝光或参与漏斗，本报告不判断低参与成因，也没有证明这些机制必然增加人数。</p></details>'
 rows=''.join(f'<tr><th><a href="#case-{c["id"]}">{e(c["app"]+" · "+c["name"])}</a></th><td>{e(c["costs"]["金钱"])}</td><td>{e(c["reward"])}</td><td>{e(c["fit"])}</td></tr>' for c in cases.values())
 comps=[]
 for c in analysis['analysis_process']['comparisons']:
  comps.append(f'<details><summary>{e(c["design_judgment"])}</summary>'+''.join(f'<p>{e(v)}</p>' for v in c['comparison_findings'])+f'<p><strong>建议：</strong>{e(c["recommendation"])}</p><p><strong>取舍：</strong>{e("；".join(c["tradeoffs"]))}</p><p>{e("；".join(c["evidence_boundaries"]))}</p></details>')
 matrix='<section class="comparison" id="cross-case"><h2>参与门槛与付费关系对比</h2><details><summary>打开完整对比矩阵</summary><div class="table-wrap"><table><thead><tr><th>案例</th><th>付费门槛</th><th>回报与条件</th><th>适用判断</th></tr></thead><tbody>'+rows+'</tbody></table></div></details>'+''.join(comps)+'</section>'
 experiments=[]
 for p in EXPERIMENTS:
  experiments.append(f'<article class="experiment"><h3>{e(p["title"])}</h3>'+''.join(f'<p><strong>{title}：</strong>{e(p[k])}</p>' for title,k in [('方案','proposal'),('假设','hypothesis'),('指标','metric'),('停止/调整条件','stop'),('依赖','condition')])+'<p class="evidence-ref">参考：'+' · '.join(f'<a href="#case-{cid}">{e(cases[cid]["app"]+" · "+cases[cid]["name"])}</a>' for cid in p['cases'])+'</p></article>')
 experiment='<section class="comparison" id="live-opportunities"><h2>围绕参与人数的试验顺序</h2><p>先统一参与口径：用户完成一次有意义的玩法动作才计参与，浏览、模拟试玩、真实参与与付费分别记录。</p><p>先按“符合资格曝光 → 打开玩法 → 首次有效参与 → 首次付款 → 再次参与”看各步人数和分母。曝光少与打开后放弃，所需方案不同。</p>'+''.join(experiments)+'<p>消费等级与付费长挑战作为后续进阶方向。决定下一步前，仍需确认流失发生在哪一步、用户期待哪种回报、可持续权益成本上限。</p></section>'
 st=counts['new'];ds=st['discovery'];audit=f'<details class="audit" id="source-audit"><summary>来源、筛选与覆盖边界</summary><p>有效素材：45，11个玩法＋1个购买对照，11个App。新采集67张原图，正式审核35张：22通过、13拒绝；32张未进入正式准入。原23图沿用原采集和审核链，并按本次问题重新分析。</p><p>本轮发现登记{sum(ds.values())}个唯一候选：最终accepted {ds.get("accepted",0)}、rejected {ds.get("rejected",0)}、not_reviewed {ds.get("not_reviewed",0)}。正式来源handoff中的35条accepted表示允许进入采集/审核池，与最终语义22通过不是同一口径。素材流水线新增collected22、rejected13；未正式审核的32张不算有效截图。</p><p>本轮来源查询{counts["source_attempts"]}次；状态：{e(str(counts["source_access"]))}。UI Notes会员浏览器搜索、App库、OCR、原图和滚动可用。王者荣耀App库无结果后转官方公开公告；文本抓取unknown不是不可访问。第一次能力检查的千岛185社区页另存初筛，不进入67张批量清单或有效池。</p><p>报告11个App均有有效图，报告范围产品fallback open 0；具体流程缺口逐案列出。发现阶段其他未审产品的fallback保留在原生输出，不解释为完成这些产品研究。</p><p>战令两图来自2020官方公告；付费进阶规则为同一公告正文，未取得支付UI。全部历史价格、资格和玩法当前运营未实测；没有本人付款、邀请、抽取、兑奖或发货验证。不计算未知概率和预期现金收益。</p><p>停止原因：关键付费关系已有跨产品比较，继续零散命中对本次问题增量有限；未宣称网站耗尽。来源访问记录为浏览完成后的交接汇总，实际发现/采集时间与DOM留存。原Skill只做字段、证据关联、质量、分类及分析结构校验；语义和结论是Agent自查，非独立验证。</p><p>'+link('audit/discovery-ledger.json','发现与处置')+link('audit/screenshot-manifest.json','下载原图清单')+link('audit/source-attempts.json','来源尝试')+link('audit/semantic-reviews.json','逐图语义审核')+link('audit/analysis.json','分析底稿')+link('audit/verification.json','验证记录')+'</p></details>'
 header=f'<header><h1>{e(analysis["title"])}</h1><p><strong>结论：</strong>{e(analysis["overall"]["statement"])}</p><p><strong>建议：</strong>{e(analysis["overall"]["recommendation"])}</p></header>'
 return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e(analysis['title'])+'</title><style>'+CSS+EXTRA+TOC_CSS+'</style></head><body>'+render_toc(plan)+'<main id="report-top">'+header+version+'<details><summary>现状与待验证问题</summary><p>用户提供：当前玩法类似哔哩哔哩魔力赏，参与人数少。尚无现状图、流量、参与及付款数据。</p><p>可能需要检查触达不足、主题吸引力、规则理解和首次参与门槛，但目前不能认定任何一项是成因。先拆漏斗，再选择对应试验。</p></details>'+''.join(body)+matrix+experiment+audit+'</main><dialog id="viewer"><button type="button" aria-label="关闭" onclick="document.getElementById(\'viewer\').close()">×</button><img id="viewer-image" alt=""></dialog><script>'+JS+TOC_JS+'</script></body></html>'
