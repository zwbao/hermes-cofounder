# TUTORIAL — 从零搭建你公司的 AI 联合创始人

> 跟着走完，你会得到一个常驻的 AI 联合创始人：它认识你的团队和项目（世界模型），
> 每 10 分钟巡检 GitHub 并给出有立场的评审，每周一交复盘（含自曝哪些判断被证伪），
> 敢对你说「我不同意」，且永远不替你做不可逆决定。
>
> 预计用时：安装 1 小时 · 搭建半天 · 影子期 1–2 周（日均 10 分钟）。
> 原理与设计见 [docs/PARADIGM.md](docs/PARADIGM.md)，流程全景见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

---

## 0. 前置条件

- macOS / Linux，Python ≥ 3.10；
- 一台能 24/7 常驻的机器（Mac mini / NUC / 常开笔记本。若行业红线要求数据本地化，不要用 VPS）；
- [gh CLI](https://cli.github.com/)：`brew install gh && gh auth login`
  （建议用 fine-grained PAT：仅你的 org 仓库，权限 contents:read + pull requests:read/write）；
- 一个 LLM API key（OpenRouter / Anthropic / …，hermes 支持十几种 provider）；
- 你团队的 IM（飞书 / Slack / Discord / Telegram …，hermes 有 17 个平台适配器）。

## 1. 安装

```bash
git clone -b cofounder <本仓库地址> hermes-cofounder
cd hermes-cofounder
pip install -e .            # 安装 hermes-agent 及依赖
hermes setup                # 配置模型 provider / API key（写入 ~/.hermes/）
hermes doctor               # hermes 自身体检
```

接你的 IM（以飞书为例）：在飞书开放平台建自建应用（最小权限：收发消息），把
`FEISHU_APP_ID` / `FEISHU_APP_SECRET` 写入 `~/.hermes/.env`，gateway 用 WebSocket
长连接，**不需要公网 IP**。其它平台见上游 `gateway/platforms/` 文档。

## 2. 初始化

```bash
python -m cofounder init
```

生成 `~/.hermes/cofounder/company.yaml`（配置骨架）和 `interview.md`（访谈问卷）。
这份 company.yaml 就是你公司唯一要定制的东西——**五个输入**：北极星、人格取材轴、
名册、工具栈、红线。

## 3. 搭建（二选一）

### 路径 A · 对话式（推荐）——让 agent 陪你建

```bash
hermes    # 启动交互会话
```

对它说：**「加载 cofounder-onboarding skill，帮我搭建我们公司的 AI 联合创始人」**。

它会：访谈你（五组问题）→ 按你公司的定位轴全球检索创始人 DNA 并蒸馏成品格（人名只进
取材记录，品格文本零点名）→ 写好 company.yaml → 跑 generate → 跑 doctor → 给你交代
影子期规则。你只需要回答问题和拍板。

### 路径 B · 手动

1. 打开 `~/.hermes/cofounder/interview.md`，逐题回答（多名核心成员分开答再对齐更好）；
2. 把答案填进 `~/.hermes/cofounder/company.yaml`（全量替换示例值）：
   - `character_traits` 最花心思：每条 = `{name, rule, anti}`，rule 写成
     「当…时，我…」的第一人称行为规则，**不出现任何人名**；
   - 暂时写不出品格可以留空——SOUL 会带两条不变量品格（诚实直言 / 智识诚实）先跑起来；
3. 生成：

```bash
python -m cofounder generate --cron
```

这一步做四件事：渲染 SOUL.md（自动过零点名 lint 和 20k 长度检查，写入 `~/.hermes/SOUL.md`）、
bootstrap 世界模型（名册/项目/资源 → `world.db`）、安装三个 skill、创建两个 cron job
（`cofounder-event-watch` 每 10 分钟 GitHub 巡检、`cofounder-weekly-review` 周一早复盘）。

## 4. 验收

```bash
python -m cofounder doctor
```

逐项修到没有阻塞项。然后做三个抽查：

```bash
python -m cofounder wm get <你的某个项目>     # 世界模型与现实一致？
python -m cofounder gh poll                   # 能拉到真实 commit 并正确 triage？
cat ~/.hermes/SOUL.md                         # 逐节读一遍：这像「你想要的联创」吗？
```

SOUL 不满意就改 company.yaml 重跑 generate（原 SOUL 自动备份）。

## 5. 启动 + 影子期（1–2 周，不要跳过）

```bash
hermes gateway    # 常驻：接 IM + 驱动 cron（建议用 launchd/systemd 守护）
```

初始状态是**影子模式**（`rollout.live` 未开）：它每 10 分钟巡检、正常思考评审，
但**不公开回帖、不进群发言**，产出落在 `~/.hermes/cron/output/<job_id>/`。

影子期你每天花 2 分钟，就两个命令：

```bash
python -m cofounder outputs                  # 看最新巡检/复盘产出（含判断编号 #id）
python -m cofounder feedback <id> useful     # 给判断打分：useful / noise / wrong / changed
```

四个 verdict 的含义：`useful`=有用；`noise`=废话；`wrong`=看错了（会自动推翻留痕，
周复盘自曝）；**`changed`=这条判断改变了你的一个真实决策**——这是整个产品的核心命题指标。
首跑想立刻看到评审效果：`python -m cofounder gh poll --since 7d` 回看一周事件。

太吵/太模板 → 调 company.yaml 的 `budgets.triage` 与 `daily_substantive_comments`，
或改品格措辞，重跑 `generate --cron`。

**出影子期标准（记分卡自动判定）**：

```bash
python -m cofounder scorecard
```

- ≥10 条评分且有用率 ≥70% → 达标，可正式上线；
- 同时盯核心命题：**4 周内至少 1 次 `changed`**。如果连续 4 周为零，诚实面对——
  要么校准不够，要么「AI 联创」对你不成立，这个产品自己的北极星就是这条。

## 6. 正式上线

company.yaml 改两处，然后重新生成：

```yaml
rollout:
  live: true
stack:
  im: { adapter: feishu, primary_channel: <目标群> }
```

```bash
python -m cofounder generate --cron    # cron 的 deliver 会切到 IM，评审开始真实回帖
```

建议节奏：先开一个核心开发群 + 一个仓库，一周后再全量。

## 7. 日常运营（永续）

- **周一**收周复盘：按项目节奏/风险/建议 + 「上周我的判断哪些被证伪/被采纳」；
- **人工补录**感知层看不见的事实（会议结论、口头承诺、外部触点）：
  `python -m cofounder wm log --entity X --source manual --content "…"`；
- **随时问它**：在 IM 里 @ 它「现在各项目节奏如何」——它会先查世界模型再答；
- **SOUL 修订**：连续两周同类误判 → 改 company.yaml → `generate`（每周至多改一次，防人格漂移）；
- **备份**：`~/.hermes/` 每日快照（world.db 是你公司搬不走的资产）。

## 8. 故障排查

| 症状 | 处方 |
|---|---|
| 什么都不评 | `python -m cofounder gh poll` 手动跑：repo 名对吗？gh 登录了吗？cursor 是否卡住（world.db 的 cursors 表） |
| 评论太吵 | `daily_substantive_comments` 调小；triage 的 `skip` 加 `diff<30`；deep 收窄到关键路径 |
| 全是模板话 | company.yaml 补 `character_traits` 的触发条件与反例；项目 `focus`/`top_risk` 填具体 |
| 引用名人了 | `python -m cofounder lint <产出文件>` 定位 → 重写 SOUL 品格；名人只许进 `dna_sources` |
| 判断总过期 | doctor 看「最旧感知游标」；gateway 是不是没常驻 |
| SOUL 超 20k | 品格砍到 6 条以内；红线合并同类项。SOUL 是宪法不是教材 |
| cron 没跑 | gateway 进程在吗？`hermes cron list` 看 job 状态 |

## 9. 想深入

- **填好的完整示例**：[examples/forgeloop-devtools.yaml](examples/forgeloop-devtools.yaml)
  ——五输入全部填毕的终态，重点看 `character_traits` 的合格写法；
- 设计原理（六层架构、事实/判断分离、两个社会机制）：[docs/PARADIGM.md](docs/PARADIGM.md)
- 完整方法论（含常见死法急救表）：[docs/WORKFLOW.md](docs/WORKFLOW.md)
- 每个组件对应的开源先例（STORM / pr-agent / Graphiti / elizaOS characterfile，
  借什么、为什么不同、如何组合）：[docs/RELATED-WORK.md](docs/RELATED-WORK.md)
- 本分支对上游**只增不改**（`git status` 永远干净），上游更新直接 `git pull` 合并。
