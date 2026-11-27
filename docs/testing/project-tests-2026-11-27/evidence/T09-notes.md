# 通话中头像声纹动效参考

交付：`final/report.html`。与同目录的 `assets/` 一起保存即可离线打开。

本轮检索日期：2026-11-05。纳入 Telegram（2023 官方视频原速片段）、WhatsApp（2022 iOS beta 静态图）、Facebook Live Audio Rooms（2021 官方静态发布图，历史语音房延展）。这是一份小样本方向参考，动态同步及完整状态切换尚未验证。

数据位置：`input/sources-input.json` 为实际来源与候选处置登记；`input/captures.json` 保存公开素材及提取方式；`input/semantic-reviews.json` 为逐图审核；`stage3c/` 为审核产物；`input/classification-plan.json`、`input/analysis.json` 为分类及分析的维护源；`final/report_data.json` 是生成快照。`raw/` 保留原始媒体，`plan/` 和 `evidence/` 的报告属于中间阶段，不作为交付。

正式入口为 `${CODEX_HOME}/skills/competitor-analysis/scripts/run`。依次使用 task + sources + captures + semantic-reviews 生成 stage3c，执行 `input/normalize_reviewed.py` 记录公共素材下载的准确来源类型，再使用 task + reviewed-materials + classification-plan + analysis 生成 final。归档的素材可直接使用，不需要重新下载。归档时间不等于界面版本发布时间。

核验：三张竞品素材均通过语义和机械质量检查；Telegram GIF 18帧、1.2秒；本地图片与页内链接完整；桌面1280px和手机390px无横向溢出；鼠标/Enter放大、Escape关闭、独立详情开关均可用。审核由同一Agent自查完成。
