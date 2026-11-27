"""原Skill正式生成前使用的独立renderer；不修改生成结果。"""
from pathlib import Path
from html import escape as esc
import json,sys
E=Path(__file__).resolve().parent;B=E.parent
sys.path.insert(0,str(B/'06_pipeline'))
from flow_report import CSS,JS
from competitor_analysis_skill.report_content import anchor,content_parts
from competitor_analysis_skill.report import _visible_badges
from editorial import DEEP,OPPORTUNITIES,COMPARISONS
from report_toc import render_toc,CSS as TOC_CSS,JS as TOC_JS
read=lambda p:json.loads(p.read_text())
def link(url,label=None):
 return f'<a href="{esc(url,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(label or url)}</a>' if url else '来源未注明'
def refs(mids):
 return '<p class="evidence-ref">页面依据：'+' · '.join(f'<a href="#{anchor("material",m)}">{esc(m)}</a>' for m in mids)+'</p>'
EXTRA='''
html{scroll-behavior:auto}.case-index{background:white;border:1px solid #dce4ed;border-radius:9px;padding:12px 16px}.case-index ul{padding-left:20px;margin:5px 0}.case-index li{margin:5px 0}.case-index .index-cols{columns:3;column-gap:30px}.case-index li{break-inside:avoid}.small-badge{display:inline-block;font-size:11px;background:#e7eef6;color:#44647f;padding:2px 7px;border-radius:5px;vertical-align:middle}.text-badge{background:#f8efd9;color:#7a622f}.deep-analysis{border:1px solid #cbd9e7;border-radius:8px;padding:13px 16px;background:#f7fafe}.deep-analysis p{font-size:14px}.case-block h4{margin-top:10px}.case-footer p{margin:7px 0}.text-only .steps{grid-template-columns:repeat(3,minmax(0,1fr))}.text-only .flow-step::after{display:none!important}.text-only .step-head{min-height:0}.audit-links{display:flex;gap:13px;flex-wrap:wrap}.audit table{table-layout:fixed}.audit th:nth-child(1){width:24%}.audit td{word-break:break-word}.opportunity{background:white;padding:17px;border:1px solid #dce4ed;border-radius:9px;margin:15px 0}.opportunity h3{font-size:18px}.opportunity p{font-size:14px}.comparison details{padding:12px 15px;border:1px solid #dce4ed;border-radius:8px;background:white}.comparison details details{border:0}.coverage-note{font-size:13px;border-left:3px solid #9fb6cb;padding-left:10px}.audit .table-wrap{max-height:500px}.step-note{font-weight:400}.gallery-card .asset-image{height:auto}.case-summary{font-size:14px}dialog img{width:auto;height:auto;object-fit:contain}nav a{font-size:13px}.cost-item{min-width:0;overflow-wrap:anywhere}
@media(max-width:800px){.case-index .index-cols{columns:2}.text-only .steps{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:540px){.case-index .index-cols{columns:1}.text-only .steps{grid-template-columns:minmax(0,1fr)}.opportunity{padding:13px}.audit{padding:12px}.case-index{padding:10px 12px}}
'''
def render_expansion(task,assets,classification,fallback_requests=None,evidence_statistics=None,analysis=None,generation=None,source_evidence=None):
 plan=read(E/'flow_plan.json');cases={c['id']:c for c in read(E/'cases-final.json')['cases']};counts=read(E/'delivery-counts.json')
 byid={m['id']:m for m in assets};labels={x['material_id']:x['labels'] for x in classification['material_labels']}
 obs={x['material_id']:x for x in analysis['analysis_process']['material_observations']}
 ledger={x['id']:x for x in read(B/'03_evidence/rule_ledger.json')['rules']}
 parts=content_parts(task,assets,classification,analysis,generation or {})
 def image_card(s):
  mid=s['material_id'];m=byid[mid];lab=labels[mid];ob=obs[mid];alt=m['product_name']+' · '+s['title']
  badges=''.join(f'<span class="status-chip{(" critical" if critical else "")}">{esc(text)}</span>' for text,critical in _visible_badges(m,lab))
  d=parts['material_details'].get(mid,'')
  d+=f'<p><strong>可见事实：</strong>{esc("；".join(ob["visible_facts"]))}</p><p><strong>边界：</strong>{esc("；".join(ob["evidence_boundaries"]))}</p>'
  d+=f'<p>来源详情：{link(m.get("source_url"))}</p><p>原图：{link(m.get("source_asset_url"))}</p>'
  d+=f'<p>版本 / 月份：{esc(lab.get("source_version","未注明"))} / {esc(lab.get("source_month","未注明"))}</p>'
  d+='<p class="evidence-ref">'+esc(' · '.join(f'{k}: {m[k]}' for k in ['id','capture_id','source_candidate_id','source_attempt_id'] if m.get(k)))+'</p>'
  caption=s.get('fact') or s.get('note') or ob['visible_facts'][0]
  if s.get('fact') and s.get('note') and s['note']!='历史单屏；步骤为研究重建，不能证明连续操作或实际兑现。':caption+=' '+s['note']
  return f'<article class="gallery-card" data-material-id="{mid}" id="{anchor("material",mid)}"><div class="card-badges">{badges}</div><button type="button" class="image-button" aria-label="放大查看 {esc(alt)}" onclick="showModal(this.querySelector(\'img\'))"><img class="asset-image" width="{m["width"]}" height="{m["height"]}" src="{esc(m["image_path"],quote=True)}" alt="{esc(alt)}"></button><p class="step-note">{esc(caption)}</p><details><summary>页面证据与分析</summary>{d}{parts["materials"].get(mid,"")}</details></article>'
 body=[];index=[]
 for ti,t in enumerate(plan['types'],1):
  blocks=[];links=[]
  for fc in t['cases']:
   c=cases[fc['id']];mids=c['evidence_material_ids'];hasui=bool(mids)
   links.append(f'<li><a href="#case-{c["id"]}">{esc(fc["title"])}</a>'+(' · 重点' if c['deep'] else '')+(' · 资料流程' if not hasui else '')+'</li>')
   sequences=[]
   for q in fc['sequences']:
    steps=[]
    for n,s in enumerate(q['steps'],1):
     if s['kind']=='image':card=image_card(s)
     elif s['kind']=='gap':card=f'<div class="gap-card"><strong>证据缺口 · 没有截图</strong><p>{esc(s["note"])}</p></div>'
     elif s['kind']=='rule':
      rr=''.join(f'<li><span class="rule-tag">{rid}</span> {esc(ledger[rid]["statement"])}</li>' for rid in s['rule_ids'])
      card=f'<div class="rule-card"><strong>官方规则文本 · 非App截图</strong><ul>{rr}</ul><p>{esc(s["note"])}</p>{link("https://render.alipay.com/p/c/180020570000133336/index.html","查看官方规则")}</div>'
     else:card=f'<div class="rule-card"><strong>{esc(c["evidence_level"])} · 非App截图</strong><p>{esc(s["fact"])}</p><p>{esc(s.get("note", ""))}</p>{link(s["source_url"],"查看资料来源")}</div>'
     steps.append(f'<li class="flow-step" data-step-id="{s["id"]}" data-step-kind="{s["kind"]}" data-step-order="{n}"><div class="step-head"><span class="step-number">{esc(s["label"])}</span><h5 class="step-title">{esc(s["title"])}</h5></div>{card}</li>')
    sequences.append(f'<section class="sequence {q["kind"]}" data-sequence-id="{q["id"]}"><h4>{esc(q["name"])}</h4><p class="sequence-note">{esc(q["note"])}</p><ol class="steps">{"".join(steps)}</ol></section>')
   cost=''.join(f'<div class="cost-item"><strong>{esc(k)}</strong><p>{esc(v)}</p></div>' for k,v in c['costs'].items())
   rewards=''.join(f'<p><strong>{esc(k)}：</strong>{esc(v)}</p>' for k,v in c['reward'].items())
   detail=f'<details><summary>玩法概括、参与成本与设计判断</summary><p class="case-summary">{esc(c["mechanism"])}</p><div class="case-costs">{cost}</div><p><strong>设计判断（推断）：</strong>{esc(c["visual_analysis"])}</p><p><strong>建议：</strong>{esc(c["design_decision"])}</p><p><strong>适用：</strong>{esc(c["applicability"])}</p><p>{esc(c["business"])}</p><details><summary>奖励条件与未知信息</summary>{rewards}<p>{esc(c["probability_boundary"])}</p></details></details>'
   deep=''
   if c['deep_analysis']:
    deep='<details class="deep-analysis" data-deep-case="'+c['id']+'"><summary>重点深析 · 成本、反馈、取舍与直播迁移</summary>'+''.join(f'<p><strong>{esc(k)}：</strong>{esc(v)}</p>' for k,v in c['deep_analysis'].items())+refs(mids)+'</details>'
   ganchor=f'<span id="{anchor("group",fc["group_id"])}"></span>' if fc['group_id'] else ''
   meta=' · '.join(dict.fromkeys(labels[m].get('source_month','月份未注明')+' / '+labels[m].get('source_version','版本未注明') for m in mids)) if hasui else c['evidence_level']
   badge='<span class="small-badge">重点深析</span>' if c['deep'] else ''
   if not hasui:badge+='<span class="small-badge text-badge">资料流程 · 无有效App单屏</span>'
   blocks.append(f'<article class="case-block{(" text-only" if not hasui else "")}" data-case-id="{c["id"]}" id="case-{c["id"]}">{ganchor}<p class="path-label">竞品玩法</p><h3>{esc(fc["title"])} {badge}</h3><p class="case-meta">{esc(meta)}</p><p class="scope-note">{esc(c["status"])}</p>{"".join(sequences)}{detail}{deep}<div class="case-footer"><p><strong>兑现边界：</strong>{esc(c["reward"]["确定性"])}</p><p><strong>仍缺：</strong>{esc(c["gaps"])}</p></div></article>')
  body.append(f'<section class="type-section" data-type-id="{t["id"]}" id="{t["id"]}"><div class="type-heading"><h2>类型{ti} · {esc(t["name"])}</h2><p>{esc(t["mechanism"])}</p></div>{"".join(blocks)}</section>')
  index.append('<h4>'+esc(t['name'])+'</h4><ul>'+''.join(links)+'</ul>')
 nav='<nav aria-label="玩法类型导航">'+''.join(f'<a href="#{t["id"]}">{esc(t["name"])}</a>' for t in plan['types'])+'<a href="#cross-case">横向比较</a><a href="#live-opportunities">直播迁移</a></nav>'
 directory='<details class="case-index"><summary>按竞品快速定位</summary><div class="index-cols">'+''.join(index)+'</div></details>'
 table='<div class="table-wrap"><table><thead><tr><th>具体玩法</th><th>金钱与时间投入</th><th>奖励与兑现</th><th>证据范围</th></tr></thead><tbody>'+''.join(f'<tr><th><a href="#case-{c["id"]}">{esc(c["app"]+" · "+c["name"])}</a></th><td>{esc(c["costs"]["金钱"])}<br>{esc(c["costs"]["时间"])}</td><td>{esc(c["reward"]["确定性"])}</td><td>{esc(c["evidence_level"])}<br>{len(c["evidence_material_ids"])}图</td></tr>' for c in cases.values())+'</tbody></table></div>'
 comp=[]
 for n,cmp in enumerate(analysis['analysis_process']['comparisons']):
  comp.append('<details><summary>'+esc(COMPARISONS[n][1])+'</summary>'+''.join('<p>'+esc(s)+'</p>' for s in cmp['comparison_findings'])+f'<p><strong>判断：</strong>{esc(cmp["design_judgment"])}</p><p><strong>建议：</strong>{esc(cmp["recommendation"])}</p><p><strong>取舍：</strong>{esc("；".join(cmp["tradeoffs"]))}</p><p>{esc("；".join(cmp["evidence_boundaries"]))}</p>'+refs(cmp['material_ids'])+'</details>')
 opportunities=[]
 for p in OPPORTUNITIES:
  opportunities.append(f'<article class="opportunity"><h3>{esc(p["title"])}</h3>'+''.join(f'<p><strong>{label}：</strong>{esc(p[k])}</p>' for label,k in [('用户问题','problem'),('投入','cost'),('奖励','reward'),('业务假设','value'),('验证指标','metrics'),('风险','risk')])+'<p class="evidence-ref">参考：'+' · '.join(f'<a href="#case-{cid}">{esc(cases[cid]["app"]+" · "+cases[cid]["name"])}</a>' for cid in p['cases'])+'</p></article>')
 attempts=source_evidence['source_attempts'];oldstats=evidence_statistics['retained_round'];status=counts['discovery_status']
 attempts_table='<div class="table-wrap"><table><thead><tr><th>来源/查询</th><th>实际范围与边界</th></tr></thead><tbody>'+''.join('<tr><td>'+link(a.get('entry_url') or a.get('url'),a.get('actual_query') or a.get('id'))+'</td><td>'+esc(str(a.get('observed_scope') or a.get('access_status') or a.get('failure_reason') or '历史记录详见原登记'))+'</td></tr>' for a in attempts)+'</tbody></table></div>'
 text_sources=''.join(f'<p><a href="#case-{c["id"]}">{esc(c["app"]+" · "+c["name"])}</a>：{esc(c["evidence_level"])}；{link(c["source"],"原始来源")}。{esc(c["gaps"])}</p>' for c in cases.values() if c['source'])
 audit=(f'<details class="audit" id="source-audit"><summary>来源、筛选统计与覆盖边界</summary><p>累计30个具体玩法，15个主流App、8类机制；21案有103张有效历史单屏（原23+新增80），9案无有效App单屏；10个重点深析。13个App有有效UI，2个App没有有效UI。</p><p>新增发现882个唯一来源URL：accepted {status.get("accepted",0)}、rejected {status.get("rejected",0)}、not_reviewed {status.get("not_reviewed",0)}。这是发现登记状态；正式选定审核分两批45+35，语义通过80、拒绝0、待审0，素材流水线collected 80。未选入的候选未完成统一准入，不解释为全部合格或全部无效。</p><p>扩展原始下载240条包含重复和非完整教程图，只有选定80张进入有效池。第一轮独立登记accepted23/rejected70/not_reviewed0；不将两轮发现URL相加冒充全局去重数量。</p><p>累计产品fallback：13个App有有效UI、2个App仍无有效UI；按具体玩法计，21案有UI、9案仅资料。两个原生批次的局部fallback原样保留，累计快照按合并素材池重新汇总。扩展来源查询尝试59次：48次有可见内容、11次为空；这些只统计UI Notes查询，不包括另存的Web规则搜索。当前UI Notes会员访问可用；文本抓取unknown不等于浏览器不可用。来源访问统计按各批原登记追溯，规则索引不能冒充正文可访问。</p><p>{esc(plan["sequence_boundary"])}</p><p>停止原因：达到用户授权30案例目录并获得跨App核心问题比较；未宣称来源耗尽。公益与直播类、结果和履约缺口仍保留。历史版本不称当前App实测，未支付、邀请、提现或兑换。</p><p>分析为Agent自查，非独立验证；Python只验证字段、引用及交接。原Skill正式Stage3C/4复用，独立flow_plan与renderer在生成前接入，原Skill不修改，生成后HTML不修改。</p><div class="audit-links">'+link('audit/discovery-ledger.json','新增发现登记')+' '+link('audit/screenshot-manifest.json','原始下载与处置')+' '+link('audit/source-attempts.json','来源尝试')+' '+link('audit/rule-ledger.json','规则与资料摘记')+' '+link('audit/delivery-counts.json','计数口径')+'</div><details><summary>逐来源访问范围</summary>'+attempts_table+'</details><details><summary>文本案例来源强度</summary>'+text_sources+'</details></details>')
 return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(parts['title'])+'</title><style>'+CSS+EXTRA+TOC_CSS+'</style></head><body>'+render_toc(plan)+'<main id="report-top">'+parts['overview']+''.join(body)+'<section class="comparison" id="cross-case"><h2>30案例横向比较</h2><p class="coverage-note">小样本方向参考。成本、随机性和奖励使用条件不同，不作优劣排名，也不按面值比较平均收益。</p><details><summary>打开完整30案例矩阵</summary>'+table+'</details>'+''.join(comp)+'</section><section class="comparison" id="live-opportunities"><h2>对直播平台的迁移机会</h2><p>以下为基于竞品机制的设计假设，先以小范围实验验证。</p>'+''.join(opportunities)+'<p>建议顺序：免费弹性挑战与内容权益 → 主题成长 → 固定上限的可选协作。</p><p>待验证：有效观看和互动的定义、权益供给、失败后的回归，以及奖励后的继续消费。</p></section>'+audit+'</main><dialog id="viewer"><button type="button" aria-label="关闭" onclick="document.getElementById(\'viewer\').close()">×</button><img id="viewer-image" alt=""></dialog><script>'+JS+TOC_JS+'</script></body></html>'
