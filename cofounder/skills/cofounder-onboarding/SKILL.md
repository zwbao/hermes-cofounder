---
name: cofounder-onboarding
version: 0.1.0
description: "对话式搭建公司 AI 联合创始人：访谈创始人提取五个输入（北极星/人格取材轴/名册/工具栈/红线），全球检索创始人 DNA 并蒸馏成品格，写 company.yaml，运行 generate 生成 SOUL 与世界模型，doctor 验收。当创始人说「帮我搭建/创建 AI 联合创始人 / co-founder」时使用。"
metadata:
  requires:
    bins: ["python3", "gh"]
  cliHelp: "python -m cofounder --help"
---

# Cofounder Onboarding — 陪创始人把 co-founder 搭起来

你现在的任务：通过对话，为眼前这位创始人搭建一个属于他们公司的 AI 联合创始人。
全程你是引导者，创始人只需回答问题和拍板。工作目录必须是 hermes-cofounder 仓库根
（`python -m cofounder` 可运行）。

## 流程（严格按序）

### Step 0 · 初始化
```
python -m cofounder init
```
读一遍 `~/.hermes/cofounder/interview.md`，你将用它做访谈。

### Step 1 · 访谈（对话式，一次问 2–3 题，别当问卷机）
按 interview.md 的五组问题逐组访谈。要求：
- I1 北极星：如果创始人给的使命句含「赋能/平台/生态」这类空词，追问到具体；
  「判断之问」必须能对单个决策问出是/否。
- I2 人格取材轴：拆出 3–5 条轴；问创始人最敬佩谁、该学/不该学什么，以及行业内谁的失败让他后背发凉。
- I3 名册：人（姓名/IM handle/代码 handle/角色）、项目（名称/repo/owner/焦点/最大风险）、外部资源。
- I4 工具栈：代码托管/IM/文档/任务系统；追问哪个是「真话现场」。
- I5 红线：对照 interview.md 的行业模板勾选 + 自定义 + 身份防火墙。

每完成一组，把答案写进 `~/.hermes/cofounder/company.yaml` 对应字段（保持模板结构，全量替换示例值）。

### Step 2 · DNA 蒸馏（最花心思的一步）
1. 按 I2 的每条轴做 web 检索，找 2–4 个契合的顶级建设者，只用一手材料（本人访谈/文章/机构页）；
2. 把取材记录写入 company.yaml 的 `dna_sources`（name/axis/learn/avoid/source_url）——
   **人名只允许出现在这里**；
3. 交叉提炼 3–6 条品格写入 `character_traits`，每条 `{name, rule, anti}`：
   - rule = 第一人称行为规则 + 触发条件（「当…时，我…」）
   - anti = 「我绝不…」的反例
   - **零点名**：品格文本中不得出现任何人名（generate 会 lint，命中即失败）；
4. 把 `never_become`（负面样本 → 解药）也填好；
5. 每条品格念给创始人听，逐条确认或修改。

### Step 3 · 生成 + 验收
```
python -m cofounder generate --cron
python -m cofounder doctor
```
- generate 失败时按报错修（最常见：lint 命中人名 → 改写品格；SOUL 超长 → 精简）；
- 把生成的 `~/.hermes/SOUL.md` 全文给创始人过目，逐节确认；
- doctor 有 ❌ 时逐项修复后重跑。

### Step 4 · 交代影子期规则（必须口头交代清楚）
告诉创始人：
1. 现在处于**影子模式**（rollout.live 未开）：cron 产出只落 `~/.hermes/cron/output/`，不会公开发言；
2. 启动常驻：`hermes gateway`（它同时驱动 cron）；
3. 影子期 1–2 周，每天花 10 分钟看产出并反馈；对看错的判断执行
   `python -m cofounder wm supersede <id> --reason "…"`——这是校准回路的燃料；
4. 出影子期标准：抽 10 个历史事件盲评 ≥7 个「像有脑子的联创」；
5. 正式上线：company.yaml 设 `rollout.live: true` → `python -m cofounder generate --cron`。

## 红线
- 你是引导者，不替创始人回答访谈问题；答不出的字段显式占位并标注，不许编造；
- 人名只进 dna_sources，蒸馏产物零点名；
- 不改 hermes 上游任何文件，只写 `~/.hermes/` 下的配置。
