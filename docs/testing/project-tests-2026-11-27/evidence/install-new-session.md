本地只读验证通过：实际列表中唯一同名 Skill 已读取，固定入口 `--help` 和 Python `-I -B` 导入均成功（退出码 0）。

- 加载路径：[SKILL.md](${CODEX_HOME}/skills/competitor-analysis/SKILL.md)
- 启动入口：`${CODEX_HOME}/skills/competitor-analysis/scripts/run`
- `sys.executable`：`${CODEX_HOME}/venvs/competitor-analysis/bin/python`
- 模块 `__file__`：`${CODEX_HOME}/skills/competitor-analysis/competitor_analysis_skill/__init__.py`

已读到的六项能力：

1. **结论加建议**：头部使用归纳后的结论与可选建议，不机械拼接发现。
2. **默认折叠**：现状分析、来源与筛选说明、卡片详细字段默认折叠。
3. **覆盖评估门槛**：核心问题原则上至少两个不同产品案例；`limited` 标注小样本，`insufficient` 需用户选择继续或补源。
4. **来源访问准备**：复用采集会话预检能力；实质限制一次汇总选择，登录后复查。
5. **检查点恢复**：保留完成项，仅执行可用的剩余候选；损坏项保留 ID 后移回待执行。
6. **legacy 隔离**：自然语言兼容解析隔离于 `legacy_demo.py`，正式结构化任务不调用。

全程未联网、未修改文件、未调用其他竞品 Skill，未生成报告。