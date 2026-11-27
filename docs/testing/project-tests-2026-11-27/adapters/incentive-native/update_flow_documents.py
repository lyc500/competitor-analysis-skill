# -*- coding: utf-8 -*-
"""Synchronize Markdown navigation with the user-requested report hierarchy."""
import json
import re
from pathlib import Path

B=Path(__file__).resolve().parents[1]
P=B/'06_pipeline'
plan=json.loads((P/'flow_plan.json').read_text())
cases={c['id']:c for c in json.loads((P/'research_supplement.json').read_text())['cases']}

def link(label,path):return f'[{label}](<{(B/path).resolve()}>)'
def write(path,text):(B/path).write_text(text.rstrip()+'\n')

lines=['# 按玩法类型阅读竞品流程','文档层级：玩法类型 → 具体竞品案例 → 按步骤排列的页面流程。一个类型可容纳多个案例；本轮限定四类、各一个指定案例。',
 link('打开完整流程视觉报告','05_visual_report/report.html'),
 '所有顺序都是研究重建，分支与未取得页面单独标记；不是本次真实参与或连续录屏。']
for t in plan['types']:
    lines.extend(['## '+t['name'],t['mechanism']])
    for case in t['cases']:
        lines.extend(['### '+case['title'],link('查看该案例完整分析','01_case_studies/'+case['id']+'.md')])
        for seq in case['sequences']:
            lines.extend(['**'+seq['name']+'**', ' → '.join(s['label']+' '+s['title'] for s in seq['steps']),seq['note']])
write('01_case_studies/index.md','\n\n'.join(lines))

path=B/'final_research_report.md';text=path.read_text()
text=text.replace('## 三、四个竞品案例深度分析','## 三、按玩法类型展示案例流程\n\n阅读层级为“玩法类型 → 具体竞品案例 → 步骤页面”。本轮每类一个案例；完整有序截图与分支见HTML，跨案例比较置于案例之后。\n\n'+link('按玩法类型阅读案例目录','01_case_studies/index.md'))
for t in plan['types']:
    for item in t['cases']:
        c=cases[item['id']]
        text=re.sub(r'^'+re.escape('### '+c['app']+'：'+c['name'])+r'$',
                    '### '+t['name']+'\n\n#### '+c['app']+'：'+c['name'],text,flags=re.MULTILINE)
text=text.replace('原Skill正式视觉报告按五类决策问题呈现：进入活动、作出投入、持续反馈、尾段成本、兑现边界。',
 '视觉报告按“玩法类型 → 具体竞品 → 有序流程页面”呈现。每个案例从入口、规则与参与，连续看到反馈及兑现边界；可选步骤、不同奖池和免费/付费分支分别标注。入口、投入、反馈、尾段与兑现的横向比较统一置于四案例之后。')
text=text.replace('原Skill已复用任务校验、来源登记、逐图语义与质量审核、动态分类、工作底稿/横向对比、证据引用、素材本地化和正式HTML渲染。',
 '原Skill已复用任务校验、来源登记、逐图语义与质量审核、分类/分析契约校验、工作底稿、证据引用和素材本地化。根据本轮用户反馈，独立flow_plan与生成前renderer扩展提供三级结构；原Skill原生renderer只支持一层素材分组，未将扩展冒称为原生能力。所有输入仍经正式Stage 4校验，不在生成后编辑HTML。')
text=text.replace('因此HTML承载视觉部分，四案例全量结论由本报告与规则账本承载。',
 '因此HTML中三案例展示真实页面序列，支付宝独立展示官方规则流程，完整条款仍由规则账本承载。')
write('final_research_report.md',text)

path=B/'00_research_brief.md';text=path.read_text()
text=text.replace('4. 以五个用户决策阶段分类，建立逐图观察与五组比较，再用原Skill Stage 4生成HTML；不手改HTML。',
 '4. 按用户反馈以“玩法类型 → 具体竞品 → 步骤页面”组织报告；建立逐图观察并保留五组跨案例比较，放在案例之后。原Skill Stage 4负责正式校验和资产输出，独立生成前renderer扩展负责三级展示；不改原Skill、不手改HTML。')
text=text.replace('HTML聚焦有真实视觉证据的三产品，支付宝文本分析保存在规则补充与四案例报告中。',
 'HTML包含四种类型的四个案例：三产品显示真实页面序列，支付宝显示规则重建流程并明确无App图。目录见'+link('按玩法类型阅读','01_case_studies/index.md')+'。')
write('00_research_brief.md',text)

path=B/'03_evidence/skill_audit/execution_audit.md';text=path.read_text()
text=text.replace('v2计划按5个用户决策阶段，保留版本、免费/付费/试玩状态','修订后v2分类保存3个非空案例组，独立flow_plan保存4类型→4案例→步骤；保留版本、免费/付费/试玩状态')
text=text.replace('36条Claim自查','修订后34条Claim自查')
text=text.replace('验证引用、本地化assets、生成report_data和HTML','验证引用、本地化assets、生成report_data；生成前独立renderer扩展提供三级HTML')
text=text.replace('支付宝只在方法与覆盖说明中明确文本结论，完整分析交由研究补充。','支付宝以独立官方规则流程显示，明确非App截图，且不创建虚构material或空分类组。')
addition='''

## 2026-11-12 用户反馈后的结构修订

用户明确要求“玩法类型 → 具体竞品案例 → 按步骤串联多个页面”。原先按跨产品页面阶段分组拆散了玩法，修订后以完整案例为阅读单元，横向比较后置。

原Skill原生report.py只渲染一层groups，不支持嵌套案例或没有素材的类型。独立`06_pipeline/flow_report.py`在调用原`report_bundle.write_report_bundle`前提供renderer函数；原正式分类校验、analysis v2引用校验、资产本地化和快照写入照常执行。展示层消费`flow_plan.json`中的types/cases/sequences/steps，支持同一类型多个竞品。它是本研究的独立适配，不宣称原生renderer已具备此能力；没有改原文件，也没有生成后手改HTML。

23图各使用一次；B站其他奖池购买路径与付费结果缺口、微信读书免费进度分支、拼多多进行中与终局缺口分别标明。支付宝5个规则节点不是5张截图。原阶段分组版本保留在`05_visual_report/previous-step-comparison.html`，原输入快照保留于`06_pipeline/phase1_reference/`。

修订后的可复现命令：使用competitor-analysis专用Python运行`06_pipeline/flow_report.py`，再运行`06_pipeline/update_flow_documents.py`同步Markdown。后者不读取或改写HTML。
'''
if '## 2026-11-12 用户反馈后的结构修订' not in text:text+=addition
write('03_evidence/skill_audit/execution_audit.md',text)
write('06_pipeline/README.md','''# 当前生成入口

展示结构已根据用户反馈改为：玩法类型 → 竞品案例 → 有序页面流程。

1. 历史采集与原审核文件保留，不重新搜集。
2. 使用 `${CODEX_HOME}/venvs/competitor-analysis/bin/python -B` 运行 `flow_report.py`：先验证flow_plan，再调用原Skill正式Stage 4校验/本地化，接入独立renderer生成HTML。可传`--output`生成独立副本。
3. 运行 `update_flow_documents.py` 同步文档导航和叙述。
4. 重新浏览器验收后运行 `verify_delivery.py`。

`build_analysis.py`与`build_research_documents.py`是第一版生成脚本，供审计；单独重跑会恢复初版叙述。若确需重建初版文字，应再运行本节当前入口恢复三级结构。原Skill目录未修改。
''')
print('Updated type/case/flow navigation and research documentation.')
