# Hermes-Cofounder 👥

**Build your company's AI co-founder.** Persistent world model · autonomous review & weekly retros · principled dissent · a calibration loop that keeps it honest — and irreversible decisions always stay human.

> 给每一家公司一个 AI 联合创始人：有独立人格、常驻世界模型、自动评审与周复盘、敢对你说「我不同意」、判断错了公开自曝——而且永远不替你做不可逆决定。

📖 **产品说明书 · 使用文档**：https://claude.ai/code/artifact/2204864d-b003-42f2-acb4-dce47a22abf3
🚀 **上手教程**：[cofounder/TUTORIAL.md](cofounder/TUTORIAL.md) ｜ 🧠 **设计原理**：[cofounder/docs/PARADIGM.md](cofounder/docs/PARADIGM.md)

---

## 它是什么

一个开放范式 + 工具包：你填**五个输入**（北极星 / 人格取材轴 / 团队名册 / 工具栈 / 行业红线），一条命令生成一个属于你公司的 AI 联合创始人。它必须同时满足五个判据，缺一即退化：

| 判据 | 缺了它就退化成 |
|---|---|
| 有独立人格与立场，敢反对 | 应声虫 / 加油打气机 |
| 常驻世界模型（全项目 / 全员 / 全资源） | 每次对话失忆的问答机 |
| 自动感知—评价—复盘（事件 + 周期双触发） | 要人 @ 才动的顾问 |
| 权力有边界（不可逆决定人拍板） | 失控风险 / 责任真空 |
| 有校准回路（判断可被证伪并回流） | 第二周就被静音的噪音源 |

**价值主张一句话：它不替你想，它让你更难骗自己。**
founder 缺的不是建议，而是三样结构性缺失的东西：有全局上下文的诚实反对者、不会断的纪律、反自欺机制。

## 两种形态

| 分支 | 形态 | 适合谁 |
|---|---|---|
| `skill`（本分支） | **寄生形态**：挂在你已在用的 Claude Code / Codex 上——SOUL 进 `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md` 受管块，常驻靠 OS crontab 调 headless agent，五分钟跑起来 | 已经天天用 coding agent 的人 |
| `cofounder` | **hermes 形态**：hermes-agent 独立运行时，gateway 常驻 + 17 个 IM 适配器（飞书/Slack/Discord…可 @ 它、给团队推送） | 需要 IM 常驻的团队 |

两种形态共用同一套范式、CLI、世界模型与记分卡。详见 [cofounder/docs/SKILL-MODE.md](cofounder/docs/SKILL-MODE.md)。

## 快速开始（skill 形态 · Claude Code）

```bash
git clone -b skill https://github.com/zwbao/hermes-cofounder.git
cd hermes-cofounder
python3 -m cofounder init             # 配置骨架 + 访谈问卷（→ ~/.cofounder/）
# 推荐：在 Claude Code 里说「加载 cofounder-onboarding skill，帮我搭建 AI 联合创始人」
python3 -m cofounder generate --cron  # SOUL 受管块 + skills + crontab 受管段
python3 -m cofounder doctor           # 全链路体检
bash ~/.cofounder/jobs/event-watch.sh # 手动试跑一次巡检；之后 cron 自动接管
```

hermes 形态：`git clone -b cofounder …` 后 `pip install -e . && hermes setup`，`generate --cron`，`hermes gateway`。

影子期每天 2 分钟：`cofounder outputs` 看它说了什么 → `cofounder feedback <id> useful|noise|wrong|changed` 打分 → `cofounder scorecard` 看是否达标。

## 工作原理

```
company.yaml（五个输入 —— 唯一要定制的东西）
   │ generate
   ▼
① SOUL 人格宪法（品格蒸馏自全球建设者 DNA，运行时零点名，<20k 注入）
② WORLD 世界模型（事实 append-only ⊥ 判断可推翻留痕，SQLite+FTS5）
③ SENSE 感知（cron 每 10 分钟 GitHub 巡检，规则 triage 零 token）
④ THINK 认知（事件评审 · 周复盘 · 节奏把握 · 独立异议）
⑤ ACT 行动（GitHub 回帖 · IM 推送/落文档 · 派活 subagent）
⑥ GUARD 守界（行业红线 + 审批白名单，危险动作弹卡人审）

M1 校准回路：feedback → 错判推翻留痕 → 周复盘自曝 → 记分卡
M2 信用预算：日评论上限 + 静默权 + 影子模式上线
```

## 产品自己的北极星（可证伪）

「有用」不是形容词，是 `scorecard` 每周打印的数字：影子期出口 = **≥10 条创始人评分且有用率 ≥70%**；核心命题 = **4 周内至少 1 次它的异议改变了你的一个真实决策**。连续 4 周为零——要么校准，要么诚实承认「AI 联创」对你不成立。

## 仓库结构

```
cofounder/                # 本产品的全部内容（对上游 hermes-agent 只增不改）
├─ MANUAL.md              # 产品说明书 + 完整使用文档
├─ TUTORIAL.md            # 从零到上线的分步教程
├─ docs/                  # PARADIGM（范式）/ WORKFLOW（方法论）/ RELATED-WORK（开源先例）
├─ templates/             # company.yaml / 访谈问卷 / SOUL 模板 / 世界模型 schema
├─ examples/              # 填好的完整示例配置
├─ skills/                # onboarding / dna-distill / world-model / github-review
└─ *.py                   # cofounder CLI（python -m cofounder --help）
其余全部 = 上游 hermes-agent 原样
```

## 与上游的关系

本仓库是 [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) 的分支（MIT）。全部产品能力挂在 stock hermes 的原生扩展点上（SOUL 注入 / skill / cron / 平台适配器 / 审批白名单），**不修改上游任何代码**——`main` 分支保持上游镜像，同步上游：`git fetch upstream && git merge upstream/main`（仅本 README 可能冲突，保留本文件即可）。hermes 的模型配置、17 个 IM 适配器、部署文档见上游仓库与 [hermes-agent 官方文档](https://hermes-agent.nousresearch.com/docs/)。

## License

MIT（继承上游）。范式开源——护城河不在模板里，在你公司自己的世界模型与校准历史里，那是搬不走的。
