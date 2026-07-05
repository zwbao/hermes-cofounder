---
name: cofounder-dna-distill
version: 0.1.0
description: "创始人 DNA 检索与品格蒸馏协议（STORM 式四段法）：按公司定位轴生成检索视角 → 多源一手材料检索 → 逐人 learn/avoid 卡片 → 交叉蒸馏成零点名的第一人称行为规则，最后对抗自检。当需要为 AI 联合创始人生成/修订 character_traits 时使用（通常由 cofounder-onboarding 调用）。"
metadata:
  requires:
    bins: ["python3"]
  cliHelp: "python -m cofounder lint --help"
---

# DNA Distill — 从全球建设者到你公司 co-founder 的品格

方法论移植自 [STORM](https://github.com/stanford-oval/storm)（视角驱动的多源知识策展）：
它证明了「先生成**多个提问视角**，再从每个视角向来源提问」远优于一把抓的检索。
我们把「视角」换成公司的**定位轴**，把「成文」换成**行为规则蒸馏**。

输入：company.yaml 的 `character_axes`（3–5 条定位轴）+ 访谈中创始人给出的敬佩/警惕对象。
输出：company.yaml 的 `dna_sources`、`character_traits`、`never_become` 三个字段。

## Phase 1 · 视角生成（每轴 → 检索问题）

对每条定位轴，生成 2–3 个具体检索问题。例：
- 轴「开源与社区共有」→「哪些创始人把开源社区本身做成了护城河？他们怎么处理商业化与社区的张力？」
- 轴「医疗使命驱动」→「哪些人因个人经历创办医疗公司并活过了十年？他们怎么防止使命退化成口号？」

同时生成**负面视角**：「这条轴上，谁的失败最著名？失败模式是什么？」（→ never_become 的素材）

## Phase 2 · 多源检索（一手材料优先）

每个问题做 web 检索，**来源分级**：
- ✅ 一手：本人长访谈（播客文字稿）、股东信/年信、本人博客与书、机构官方页；
- ⚠️ 二手（只作线索，不作依据）：媒体报道、传记摘录、榜单文章；
- ❌ 禁用：营销号金句合集、无出处语录。

每条轴选定 2–4 人，逐人写 **learn/avoid 卡片**追加到 company.yaml 的 `dna_sources`：

```yaml
dna_sources:
  - name: <人名——人名只允许出现在这个字段>
    axis: <哪条轴>
    learn: <该学的一个具体行为模式（不是形容词）>
    avoid: <不该学的（几乎每个人都有）>
    source_url: <一手来源链接>
```

深度调研可选：先用 gpt-researcher / STORM 跑出带引用的原始报告，存 `dna/` 归档再蒸馏。

## Phase 3 · 交叉蒸馏（材料 → 行为规则）

把所有卡片摊开，找**跨人重复出现的行为模式**（≥2 人独立佐证才够格成为品格），
每个模式写成一条品格：

```yaml
character_traits:
  - name: <品格名，4-8 字>
    rule: "当<具体触发场景>时，我<具体动作>。"     # 第一人称 + 触发条件，能对单个决策执行
    anti: "<我绝不…——这条品格最容易退化成的样子>"
```

**蒸馏质量三问**（每条都要过）：
1. 触发条件够具体吗？——「我重视长期」不合格；「当短期收入与长期信任冲突时，我选信任并说明代价」合格；
2. 一个新同事读完能预测 co-founder 在具体场景怎么行动吗？
3. 删掉这条，co-founder 的行为会有可观察的不同吗？（不会 → 删）

品格总数 3–6 条（加上生成器自带的两条不变量，SOUL 里共 5–8 条）。
同时把负面视角的素材写成 `never_become`（pattern + antidote）。

## Phase 4 · 对抗自检（交付前必过）

1. **零点名**：`python -m cofounder lint -`（把品格文本喂进去）——人名只许活在 dna_sources；
2. **冲突检测**：两两检查品格是否在同一场景给出相反指令（如「快速实验」vs「谨慎验证」
   ——必须写明优先级或合并）；
3. **抽象度检测**：把每条 rule 的触发条件遮住，若剩下的话适用于任何公司 → 打回重写；
4. **创始人确认**：逐条念给创始人，问「你愿意它按这条对你自己开炮吗？」——犹豫的条目
   要么改具体，要么删。

完成后运行 `python -m cofounder generate` 重新渲染 SOUL，并把本次蒸馏记录
`wm log --entity <公司名或 co-founder 名> --source manual --kind soul_revision` 留痕。
