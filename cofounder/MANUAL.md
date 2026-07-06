# Hermes-Cofounder 产品说明书 · 使用文档

> 版本 0.1.0 ｜ 基于 hermes-agent（stock，零改动）｜ 快速上手请读 [TUTORIAL.md](TUTORIAL.md)，本文是完整参考。

---

## 第一部分 · 产品说明书

### 1. 这是什么

**Hermes-Cofounder 为你的公司生成一个 AI 联合创始人**：一个常驻的智能体，它认识你的全部项目、成员和外部资源（世界模型），自动巡检 GitHub 并给出经营视角的评审，每周一交复盘，敢对你说「我不同意，因为……」，判断错了会公开自曝，并且永远不替你做不可逆决定。

它必须同时满足五个判据，缺一即退化：

| 判据 | 缺了它就退化成 |
|---|---|
| 有独立人格与立场，敢反对 | 应声虫 / 加油打气机 |
| 常驻世界模型（全项目/全员/全资源） | 每次对话失忆的问答机 |
| 自动感知—评价—复盘（事件+周期双触发） | 要人 @ 才动的顾问 |
| 权力有边界（不可逆决定人拍板） | 失控风险 / 责任真空 |
| 有校准回路（判断可被证伪并回流） | 第二周就被静音的噪音源 |

### 2. 它解决什么问题

founder 真正缺的不是「建议」（任何人都能把问题贴进聊天机器人），而是三样结构性缺失的东西：

1. **有全局上下文的诚实反对者**——员工不敢反对你，投资人有仓位，advisor 一个月 30 分钟。同时具备「上下文 + 敢说 + 无利益冲突」的角色，多数 founder 一个都没有；
2. **不会断的纪律**——周复盘、决策日志、北极星对账，人人知道该做、没人坚持得下来；
3. **反自欺机制**——公司很少死于不够聪明，多数死于自我欺骗的时间太长。

**价值主张一句话：它不替你想，它让你更难骗自己。**

与「自己用 ChatGPT/Claude」的差值有四个，全部是结构而非模型能力：持续世界模型（聊天每次失忆）、主动性（你不问它也巡检）、校准历史（建议质量可审计）、反谄媚宪法（异议义务 + 静默权写死在人格里）。

### 3. 适用对象

- ✅ **1–5 人的技术型团队，尤其 solo founder**；工作发生在 GitHub + IM 上；想要真相不是认同感；
- ❌ 大组织（问题是政治不是信息）、工作不在代码平台上的公司（感知层瞎一半）、想要啦啦队的 founder（第二周就会关掉它）。

### 4. 它不是什么

- ❌ 不是你的数字孪生——镜像会放大你的盲区，第三方视角才是价值；
- ❌ 不是名人 cosplay——顶级建设者是训练材料，蒸馏后运行时零点名；
- ❌ 不是代码审查 CI——逐行代码质量给 pr-agent 类工具，它只做经营与全局判断；
- ❌ 不是决策者——融资、解雇、签约、对外发布，它只到「起草 + 建议」，人拍板。

### 5. 工作原理（六层 + 两机制）

```
你的公司 (company.yaml：北极星/取材轴/名册/工具栈/红线 —— 唯一需要定制的五个输入)
   │  python -m cofounder generate
   ▼
① SOUL 灵魂     人格宪法 → ~/.hermes/SOUL.md（hermes 注入 system prompt 首位，<20k 字符）
② WORLD 世界模型 ~/.hermes/cofounder/world.db：
                  observations（事实，append-only，带来源时间戳）
                  ⊥ assessments（它的判断，带置信度/溯源/可推翻标记）
③ SENSE 感知    cron 每 10 分钟 gh poll：增量拉 commit/PR → 规则 triage（零 token）
④ THINK 认知    事件评审（三要素）· 周复盘 · 节奏把握 · 独立异议
⑤ ACT 行动      GitHub 回帖（gh CLI）· IM 收发/落文档（hermes 平台适配器 + skills）
⑥ GUARD 守界    红线 + hermes 审批白名单（危险动作弹卡人审，不开旁路）

机制 M1 校准回路：你 feedback → 错的判断被推翻留痕 → 周复盘自曝 → 记分卡
机制 M2 信用预算：规则 triage + 每日实质评论上限 + 静默权 + 影子模式上线
```

数据流一次巡检的完整路径：`cron 触发 → gh poll 拉新事件并 triage → 摘要注入 agent prompt → agent 按 SOUL 评审 → 回帖/推送（影子期只落本地）→ 观察与判断写回 world.db → 你 feedback 打分 → 记分卡累积`。

### 6. 产品自己的北极星（可证伪）

本产品对你「有用」的定义是可测量的，`scorecard` 自动判定：

- **影子期出口**：≥10 条你的评分，且有用率 ≥70%；
- **核心命题**：4 周内 ≥1 次它的异议**改变了你的一个真实决策**（`feedback <id> changed`）。连续 4 周为零——要么校准，要么诚实承认「AI 联创」对你不成立。

### 7. 安全与数据

- 全部数据在你机器上：`~/.hermes/`（世界模型、SOUL、cron 产出）——建议每日快照备份；
- GitHub 凭证用 fine-grained PAT（仅你的 org：contents:read + PR read/write）；
- 行业红线（医疗不行医 / 金融不荐投 / 法律不出意见…）+ 通用红线（不可逆决定人拍板、对外先确认）写死进 SOUL 宪法层，不随配置放宽；
- 对 hermes-agent 上游**只增不改**，`doctor` 会验证 `git status` 干净。

---

## 第二部分 · 使用文档

### 8. 系统要求

| 项 | 要求 |
|---|---|
| 操作系统 | macOS / Linux（需 24/7 常驻的机器；有 PII 本地化红线时勿用 VPS） |
| Python | ≥ 3.10 |
| 必备工具 | `gh` CLI（已 `gh auth login`）、git |
| LLM | 任一 hermes 支持的 provider（OpenRouter/Anthropic/本地 ollama 等十余种） |
| IM | 飞书/Slack/Discord/Telegram/钉钉/企微…（hermes 17 个适配器；飞书走 WebSocket 免公网） |

### 9. 安装

```bash
git clone -b cofounder <仓库地址> hermes-cofounder
cd hermes-cofounder
pip install -e .          # 安装 hermes-agent 及依赖
hermes setup              # 配置模型 provider / API key
hermes doctor             # hermes 自身体检
python -m cofounder init  # 生成 ~/.hermes/cofounder/company.yaml + 访谈问卷
```

### 10. 搭建你的 co-founder

**路径 A · 对话式（推荐）**：`hermes` 启动会话，说「加载 cofounder-onboarding skill，帮我搭建我们公司的 AI 联合创始人」。agent 会访谈你、检索 DNA、蒸馏品格、写配置、生成、验收。

**路径 B · 手动**：完成 `~/.hermes/cofounder/interview.md` 访谈 → 填 `company.yaml` → `python -m cofounder generate --cron` → `python -m cofounder doctor`。

品格写不出来可以先空着（SOUL 自带两条不变量品格），照着 [examples/forgeloop-devtools.yaml](examples/forgeloop-devtools.yaml) 看合格终态长什么样。

### 11. company.yaml 配置参考（五个输入）

| 字段 | 输入 | 说明 |
|---|---|---|
| `meta.company / cofounder_name / language` | — | 公司名、它的名字（它是同事不是功能）、输出语言 |
| `north_star.mission` | I1 | 一句话使命（禁空词） |
| `north_star.judgment_question` | I1 | 每个判断要过的那道题，如「这让某个真实患者更好了吗」 |
| `north_star.real_win_metrics / vanity_metrics` | I1 | 真实指标 / 它会主动戳破的虚荣指标 |
| `character_axes` | I2 | 3–5 条定位轴，DNA 检索的视角来源 |
| `dna_sources` | I2 | 取材记录 `{name, axis, learn, avoid, source_url}`——**人名只允许出现在这里** |
| `character_traits` | I2 | 蒸馏产物 `{name, rule, anti}`：rule=「当…时，我…」，anti=「我绝不…」，零点名 |
| `never_become` | I2 | 负面样本 `{pattern, antidote}` |
| `merciless_on` | I2 | 它最不留情面的领域 |
| `voice.tone / examples` | I2 | 语气词 + 2–4 条「它会怎么说话」的原话样例（样例比形容词更锁人格） |
| `roster / projects / resources` | I3 | 名册：人（handle/角色/焦点）、项目（repo/owner/焦点/最大风险）、外部资源 |
| `stack` | I4 | code/im/docs/tasks 各用什么；`truth_scene` 标注团队真话现场 |
| `red_lines.industry_pack` | I5 | `medical / fintech / legal / education / generic` |
| `red_lines.custom / identity_firewall` | I5 | 公司自定义红线 / 身份防火墙 |
| `budgets.daily_substantive_comments` | 运营 | 每日实质评论上限（默认 5），超出并入周复盘 |
| `budgets.triage.skip / deep` | 运营 | 规则分级：`docs-only`、`lockfile`、`diff<N`；`pr`、`path:GLOB` |
| `cadence.event_watch / weekly_review` | 运营 | 巡检频率（默认 every 10m）/ 周复盘时刻（默认周一 09:00） |
| `rollout.live` | 运营 | 未设 = 影子模式（不公开发言）；达标后设 `true` 并重跑 `generate --cron` |

改任何字段后重跑 `python -m cofounder generate --cron` 生效（原 SOUL 自动备份）。

### 12. CLI 命令参考

所有命令在仓库根运行（`python -m cofounder …`）。

**搭建与体检**

| 命令 | 用途 |
|---|---|
| `init [--force]` | 初始化配置骨架 + 访谈问卷到 `~/.hermes/cofounder/` |
| `generate [--cron]` | 渲染 SOUL（自动过零点名 lint + 20k 长度检查）+ bootstrap 世界模型 + 安装 skills；`--cron` 同时创建/更新两个 cron job |
| `doctor` | 全链路体检（依赖/配置/SOUL/世界模型/cron/skills/上游零改动），有阻塞项时退出码 1 |
| `lint <file\|->` | 零点名检查（内置名人名单 + 你的 dna_sources），命中退出码 1 |

**感知与产出**

| 命令 | 用途 |
|---|---|
| `gh poll [--since 7d]` | 增量巡检所有带 repo 的项目：拉 commit/PR → 规则 triage → 输出事件摘要（cron 用它注入 prompt；手动跑用于调试/首跑回看） |
| `outputs [-n 3] [--lines 25]` | 查看最新的 cron 巡检/复盘产出（影子期每天第一个命令） |

**校准与度量（影子期的日常）**

| 命令 | 用途 |
|---|---|
| `feedback <id> useful\|noise\|wrong\|changed [--note]` | 给判断 #id 打分。`wrong` 自动推翻留痕；**`changed`=这条改变了你的真实决策（核心命题指标）** |
| `scorecard [--window 28d]` | 有用性记分卡：判断产出量、你的评分分布与有用率、影子期出口判定、核心命题状态 |

**世界模型（`wm` 子命令）**

| 命令 | 用途 |
|---|---|
| `wm get <实体> [--limit 10]` | 实体全景：属性、**认知截至时间**、最近观察、现行判断（含编号 #id） |
| `wm search "<关键词>"` | FTS 全文检索事实层 + 判断层 |
| `wm brief [--window 7d]` | 全局摘要：项目节奏/人员负载/校准素材/预算/记分卡（周复盘的素材源） |
| `wm log --entity X --content "…" [--source manual] [--kind note] [--url …]` | 人工补录事实（会议结论、口头承诺、外部触点——感知层看不见的） |
| `wm assess --entity X --content "…" [--kind review\|pace\|risk\|alignment\|dissent] [--confidence 0.7] [--based-on "[ids]"]` | 写入判断（agent 用，人也可用） |
| `wm supersede <id> [--with "新判断"] [--reason "…"]` | 推翻判断，历史留痕 |
| `wm upsert --kind project\|person\|resource --name X [--attrs JSON] [--aliases …] [--status …]` | 建/更实体（新项目、新成员、新投资人） |
| `wm budget [--spend N]` | 查看/扣减今日实质评论预算 |

### 13. Skills 参考（安装到 `~/.hermes/skills/`，agent 自动可用）

| Skill | 触发时机 | 职责 |
|---|---|---|
| `cofounder-onboarding` | founder 说「帮我搭建 AI 联合创始人」 | 访谈 → 调 dna-distill → 写配置 → generate → doctor → 交代影子期规则 |
| `cofounder-dna-distill` | 生成/修订品格时 | STORM 式四段协议：视角生成 → 一手材料检索 → learn/avoid 卡片 → 蒸馏 + 对抗自检 |
| `cofounder-world-model` | 任何实质判断/复盘 | 先查再评、认知时效自标、判断留痕、被证伪即推翻 |
| `cofounder-github-review` | event-watch cron 每次巡检 | 深评三要素、大 diff 压缩、只评新增行、影子模式禁回帖、预算管控、静默权 |

### 14. 运营手册

**启动**：`hermes gateway`（常驻进程 = IM 接入 + cron 驱动；建议 launchd/systemd 守护）。

**影子期（1–2 周，每天 2 分钟）**：

```bash
python -m cofounder outputs              # 看它今天说了什么（产出里带判断编号）
python -m cofounder feedback <id> <verdict>   # 打分
python -m cofounder scorecard            # 随时看是否达标
```

太吵 → 调小 `daily_substantive_comments`、triage 的 `skip` 加 `diff<30`；太模板 → 品格补触发条件与反例、项目 `focus/top_risk` 填具体。

**正式上线**：`scorecard` 达标后，company.yaml 设 `rollout.live: true` + 填 `stack.im.primary_channel` → `generate --cron`。建议先开一仓一群，一周后全量。

**永续运营**：周一读周复盘（含判断复核 + 记分卡）；感知层看不见的事实用 `wm log` 补录；连续两周同类误判 → 改配置重 generate（每周至多一次，防人格漂移）；`~/.hermes/` 每日备份（world.db 是搬不走的资产）；上游更新 `git pull` 直接合并。

**成本**：triage 纯规则零 token；日常量级（约 20 commit/天 + 周复盘）在个位数美元/天，取决于所选模型；provider 侧设月度限额。

### 15. 故障排查

| 症状 | 处方 |
|---|---|
| 什么都不评 | 手动 `gh poll`：repo 名对吗？`gh auth status` 过吗？world.db 的 cursors 是否卡住 |
| 评论太吵 | 预算调小；triage 收紧；回炉影子期一周 |
| 全是模板话 | 品格加触发条件与反例；`focus/top_risk` 写具体；voice.examples 补原话样例 |
| 引用名人 | `lint` 定位 → 重写品格；人名只许进 dna_sources |
| 判断总过期 | `doctor` 看最旧感知游标；gateway 是否常驻 |
| SOUL 超 20k | 品格 ≤6 条、红线合并同类项；SOUL 是宪法不是教材 |
| cron 没跑 | gateway 进程在吗？`hermes cron list` 查状态 |
| doctor 报上游有改动 | 本分支应只增不改；检查是否误改了 hermes 源文件 |

### 16. 延伸阅读

- 分步教程：[TUTORIAL.md](TUTORIAL.md)
- 设计原理（六层架构、事实/判断分离、反模式清单）：[docs/PARADIGM.md](docs/PARADIGM.md)
- 方法论全景（Day 0 → 永续校准、常见死法急救表）：[docs/WORKFLOW.md](docs/WORKFLOW.md)
- 开源先例映射（STORM / pr-agent / Graphiti / characterfile）：[docs/RELATED-WORK.md](docs/RELATED-WORK.md)
- 完整示例配置：[examples/forgeloop-devtools.yaml](examples/forgeloop-devtools.yaml)
