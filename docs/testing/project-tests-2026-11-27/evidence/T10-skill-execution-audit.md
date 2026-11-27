# 原Skill复用与适配记录

## 原件与版本

原件位于 `${CODEX_HOME}/skills/competitor-analysis/`。本轮未写入该目录，不改README、SKILL、代码或测试，不提交/推送。GitHub最新核验提交为 `dd2f24c77040a967235d7a9f0539b83c0ad4f0d4`（2026-10-29）。`comparison.json`保存11文件本地SHA256与远端Git blob比较；10项一致，SKILL.md仅附本地安装说明，上游内容一致。最终再次核验见verification.json。

## 已直接复用

| 能力 | 本轮实际动作 | 边界 |
|---|---|---|
| 任务拆解与校验 | task.json、user_only规划，Stage 1生成 | 只规划4案例，不自动扩展 |
| 来源发现登记 | Agent实际浏览UI Notes，sources.json登记7次尝试、93候选和23候选池；Python校验跨阶段关系 | 发现判断来自Agent，不是Python自动语义搜索 |
| 浏览器采集 | 原生capture_sources确实运行到Chromium启动；失败诊断保存 | MachPort权限拒绝；没有成功的原生网页截图 |
| 原图采集适配 | 用户开通会员后复用IAB会话，详情页正常导出93张真实单屏 | 不是绕过付费，不保存凭据；不是独立Playwright共享IAB认证 |
| 语义与质量审核 | 23图实际全尺寸目视检查，正式Stage 3C输出reviewed_materials及fallback | Python只验证契约/机械质量，不代替视觉判断；70图排除保留理由 |
| 动态分类 | 修订后v2分类保存3个非空案例组，独立flow_plan保存4类型→4案例→步骤；保留版本、免费/付费/试玩状态 | 支付宝无图，不建空组，不凑齐4产品图 |
| 对比与深析 | 每图事实、边界与建议；5组比较全部覆盖23图；修订后34条Claim自查 | 自查independent:false，无独立审查或效果验证 |
| 证据与正式报告 | Stage 4消费原正式审核输出，验证引用、本地化assets、生成report_data；生成前独立renderer扩展提供三级HTML | 不手改HTML；所有修改只回到analysis/classification输入重生成 |

## 独立补充的数据

`rule_ledger.json`保存35条可定位官方/历史UI条目并与截图关联；`research_supplement.json`保存四案例五类成本、流程、兑现、业务推断和五项迁移机会；CSV矩阵与Markdown由独立脚本生成。它们位于本研究目录，不修改原Skill数据契约。

原视觉Claim引用只支持material/group/current_state，不能直接塞入任意文本规则ID。支付宝以独立官方规则流程显示，明确非App截图，且不创建虚构material或空分类组。不得把官方Web规则截图当移动App页面。

验收发现状态词适配问题：semantic_review允许的完整加载值为`loaded`，report.py的简短状态标签却以`loaded_complete`作为正常值。直接沿用会误标“加载状态受限”。本轮仅在独立classification_plan中映射为`render_state:loaded_complete`，同时保留`semantic_render_state:loaded`；原语义审核和原Skill代码均未改变。由正式Stage 4重生成纠正，不手改HTML。

## 采集/访问记录的真实边界

会员升级后实际验证搜索、详情、原图与翻页，再继续已保存候选。来源登记的时间为结构化handoff冻结时刻，字段明确不把它伪装成每次早先操作的精确发生时间。当前检查能力已恢复，因此正式交接decision为not_required；这是当前无权限阻断，不是补造用户历史精确选择或免费可访问。此前会员限制与恢复在研究记录中说明。

原生Chromium失败属于本机执行环境，不属于支付宝网页或UI Notes认证失败。`native_capture_diagnostic.json`保留原错误。没有成功运行`--capture-sources`批量采集的声明。App屏幕的capture_method明确是browser_original_asset_export。

## 复现

使用已安装Skill的`${CODEX_HOME}/skills/competitor-analysis/scripts/run`。先读取本目录06_pipeline的task/sources/captures/semantic_reviews，以正式Stage 3C生成reviewed_materials；再使用reviewed-materials-file、classification-plan-file、analysis-file，以正式Stage 4生成05_visual_report。完整命令与验收输出见verification.md。

不得以复现名义重新购买、邀请或提现。未来需补充页面时沿用ID和检查点，避免重复计数。


## 2026-11-12 用户反馈后的结构修订

用户明确要求“玩法类型 → 具体竞品案例 → 按步骤串联多个页面”。原先按跨产品页面阶段分组拆散了玩法，修订后以完整案例为阅读单元，横向比较后置。

原Skill原生report.py只渲染一层groups，不支持嵌套案例或没有素材的类型。独立`06_pipeline/flow_report.py`在调用原`report_bundle.write_report_bundle`前提供renderer函数；原正式分类校验、analysis v2引用校验、资产本地化和快照写入照常执行。展示层消费`flow_plan.json`中的types/cases/sequences/steps，支持同一类型多个竞品。它是本研究的独立适配，不宣称原生renderer已具备此能力；没有改原文件，也没有生成后手改HTML。

23图各使用一次；B站其他奖池购买路径与付费结果缺口、微信读书免费进度分支、拼多多进行中与终局缺口分别标明。支付宝5个规则节点不是5张截图。原阶段分组版本保留在`05_visual_report/previous-step-comparison.html`，原输入快照保留于`06_pipeline/phase1_reference/`。

修订后的可复现命令：使用competitor-analysis专用Python运行`06_pipeline/flow_report.py`，再运行`06_pipeline/update_flow_documents.py`同步Markdown。后者不读取或改写HTML。
