# SKILL 形态 — 寄生在 Claude Code / Codex 上运行

> `skill` 分支：不需要 hermes-agent 运行时。你的 co-founder 以「受管块 + skills + OS cron」
> 的形态寄生在你已经在用的 coding agent 上。范式六层与两机制不变（见 PARADIGM.md §6：
> 任何满足最小能力集的运行时都能承载——Claude Code 与 Codex 都满足）。

## 形态对照

| 范式层 | hermes 形态（cofounder 分支） | skill 形态（本分支） |
|---|---|---|
| ① SOUL | `~/.hermes/SOUL.md` | `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md` 中的**受管块**（标记包裹、幂等更新，你自己的内容原样保留） |
| ② WORLD | `~/.hermes/cofounder/world.db` | `~/.cofounder/world.db`（同一 schema，CLI 全部通用） |
| ③④ 感知/认知 | gateway 内置 cron | **OS crontab** 定时调 headless agent（`claude -p` / `codex exec`） |
| ⑤ 行动 | 飞书等 17 个 IM 适配器 | GitHub 回帖（gh CLI）+ 本地产出；交互 = 你平时打开 Claude Code 时它就是你的联创（人格常驻 CLAUDE.md） |
| ⑥ 守界 | hermes 审批白名单 | headless 调用只授权白名单工具（`--allowedTools`），交互模式走 Claude Code 自身权限体系 |
| skills | `~/.hermes/skills/` | `~/.claude/skills/`（SKILL.md 格式通用）；codex 无 skill 目录，协议文件随仓库分发、prompt 指示先读 |

## 快速开始（Claude Code）

```bash
git clone -b skill https://github.com/zwbao/hermes-cofounder.git
cd hermes-cofounder
python3 -m cofounder init                 # 配置骨架 + 访谈问卷（→ ~/.cofounder/）
# 填 ~/.cofounder/company.yaml（meta.runtime: claude-code），或在 Claude Code 里说
# 「加载 cofounder-onboarding skill，帮我搭建 AI 联合创始人」
python3 -m cofounder generate --cron      # SOUL 受管块 + skills + job 脚本 + crontab 受管段
python3 -m cofounder doctor               # 体检
bash ~/.cofounder/jobs/event-watch.sh     # 手动试跑一次巡检（之后 cron 每 10 分钟自动跑）
```

Codex 同理：`meta.runtime: codex`，SOUL 进 `~/.codex/AGENTS.md`，job 用 `codex exec`。

## 这个形态下它怎么工作

- **定时（自动）**：crontab 受管段每 10 分钟跑 `event-watch.sh`——先 `gh poll`（纯规则 triage，
  零 token；无新事件直接退出，不启动 agent），有事件才唤起 headless agent 按评审协议深评/轻评，
  产出落 `~/.cofounder/outputs/`，非影子模式下用 `gh` 回帖；周一早跑 `weekly-review.sh` 出周复盘
  （含判断复核 + 有用性记分卡）。
- **交互（随时）**：你在任何项目里打开 Claude Code，CLAUDE.md 受管块让它始终以你的 co-founder
  人格在场——问它「现在各项目节奏如何」，它会按 world-model skill 先查 `~/.cofounder/world.db` 再答。
- **影子期与校准**：与 hermes 形态完全一致——`outputs` 看产出、`feedback <id> <verdict>` 打分、
  `scorecard` 判定出口；`rollout.live` 未开时评审不公开回帖。

## 与 hermes 形态怎么选

| 你的情况 | 选 |
|---|---|
| 已经天天用 Claude Code / Codex，想五分钟先跑起来 | **skill 形态** |
| 需要 IM 常驻（飞书/Slack 里 @ 它、给团队推送） | hermes 形态 |
| 两者都要 | 同一份 `company.yaml` + 同一个 world.db 可以共用（改 `meta.runtime` 分别 generate；世界模型路径用 `COFOUNDER_HOME` 指到同处） |

## 边界如实说明

- headless cron 调用消耗你的 Claude Code / Codex 订阅或 API 配额；
- 无 IM 常驻：它不会主动在群里说话，触达靠 GitHub 回帖 + 本地产出 + 你打开 agent 时的交互；
- crontab 依赖机器常开；卸载 = 删除 crontab 中 `# cofounder:begin/end` 之间的行 + 删受管块。
