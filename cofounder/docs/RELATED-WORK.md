# RELATED WORK — 每个组件对应的开源先例：借什么、为什么不同

> 本范式没有一个环节是凭空发明的。这张表把 pipeline 的每一步映射到成熟的开源项目：
> 搭建者可以直接借鉴其方法（部分场景可直接换用其实现）；也说明我们在哪里刻意不同。

## 组件 ↔ 先例映射

| 本范式组件 | 开源先例 | 借什么 | 为什么不直接用它 |
|---|---|---|---|
| **DNA 检索与蒸馏**（skills/cofounder-dna-distill） | [STORM](https://github.com/stanford-oval/storm)（Stanford OVAL）、[gpt-researcher](https://github.com/assafelovic/gpt-researcher) | STORM 的四段法：**视角生成 → 多源检索 → 大纲组织 → 成文润色**，以及"从不同视角向来源提问"的核心思想——我们的蒸馏协议就是它的移植（视角=定位轴，成文=品格卡） | 它们产出的是**带引用的文章**；我们要的是**行为规则**（第一人称 + 触发条件 + 反例，零点名），所以加了蒸馏与对抗自检两段 |
| **人格文件格式**（SOUL.md） | [elizaOS characterfile](https://github.com/elizaOS/characterfile) | `style` + `messageExamples` 的实践：**语气样例比形容词更能锁住人格一致性**——company.yaml 的 `voice` 字段与 SOUL ④ 的语气样例节由此而来；lore「不直接复述、只作底色」≈ 我们的 DNA 零点名 | characterfile 面向社交/角色扮演 agent；SOUL 是**经营判断的宪法**（判断协议、红线、预算意识），且受 hermes 20k 注入约束 |
| **GitHub 评审回路**（skills/cofounder-github-review） | [pr-agent](https://github.com/qodo-ai/pr-agent)（Qodo 捐给社区） | 大 diff 的**压缩策略**（按文件重要性排序、hunk 级取舍）、只评新增行、避免 nitpick、单条评论聚焦一个"最值得改的点"、增量评审（只看上次评审后的新 commit） | pr-agent 是**代码质量视角**的 reviewer；co-founder 评的是「这件事该不该做、与项目焦点/北极星的关系」——所以三要素里只有一条是代码本身。CI 级代码审查建议直接**叠加**一个 pr-agent，两者互补不冲突 |
| **世界模型**（world.db） | [Graphiti](https://github.com/getzep/graphiti)（Zep，[论文](https://arxiv.org/abs/2501.13956)）、[mem0](https://github.com/mem0ai/mem0)、[Letta/MemGPT](https://github.com/letta-ai/letta) | Graphiti 的**双时间轴**（事实何时为真 vs 系统何时得知）与「事实有效期窗口、被推翻不删除」——正是 observations.observed_at + assessments.superseded_by 的同构验证；其混合检索（向量+BM25+图遍历）是 world.db FTS5 的升级方向 | 它们管理的是**对话记忆/通用事实**；我们的关键区分是**事实层与判断层物理分离**（agent 自己的判断可审计、可证伪、可校准），这是校准回路的地基。团队规模大了以后，observations 层可以整体换成 Graphiti 后端，assessments 层的语义保留 |
| **多 agent 组织化**（派活） | [MetaGPT](https://github.com/FoundationAgents/MetaGPT)、[ChatDev](https://github.com/OpenBMB/ChatDev) | 「SOP 编码进 prompt」的思想：我们的周复盘固定结构、评审三要素就是 SOP 化 | 它们模拟**一整个软件公司的执行层**；co-founder 是**判断层**，执行派活直接用 hermes 原生 delegate_task |
| **对话式 onboarding**（skills/cofounder-onboarding） | elizaOS 生态的 characterfile 生成器、各类 project scaffolder | 「访谈 → 生成配置文件」的交互模式 | 我们多了两个硬约束：五输入的完备性检查、访谈答案即第一批 observations |

## 设计上刻意不同的三点（不是没看到先例，是不采纳）

1. **不用向量库起步**：SQLite+FTS5 对 <50 人团队的世界模型足够，零运维、可 `cp` 备份；
   向量/图检索是规模问题出现后的升级项（升级路径已在上表）。
2. **不做数字孪生**：市面上大量「clone yourself」项目（各类 digital-twin/persona-clone）
   与本范式判据 C1 直接冲突——镜像放大创始人盲区，第三方视角才是价值所在。
3. **评审不追求全覆盖**：pr-agent 类工具默认每 PR 必评；co-founder 的信用模型相反
   （静默权 + 日预算），宁可漏评不可刷屏。

## 给搭建者的组合建议

- 代码质量层：直接自托管一个 pr-agent 做 CI 级审查，co-founder 只做经营视角深评——分工清晰；
- DNA 检索需要重型调研时：先用 gpt-researcher / STORM 生成带引用的原始报告存入 `dna/`，
  再走 cofounder-dna-distill 的蒸馏与自检两段；
- 世界模型规模化：observations 迁 Graphiti，assessments 语义不变。

Sources: [STORM](https://github.com/stanford-oval/storm) · [gpt-researcher](https://github.com/assafelovic/gpt-researcher) · [pr-agent](https://github.com/qodo-ai/pr-agent) · [elizaOS characterfile](https://github.com/elizaOS/characterfile) · [Graphiti](https://github.com/getzep/graphiti) · [Zep 论文](https://arxiv.org/abs/2501.13956) · [MetaGPT](https://github.com/FoundationAgents/MetaGPT) · [ChatDev](https://github.com/OpenBMB/ChatDev) · [mem0](https://github.com/mem0ai/mem0) · [Letta](https://github.com/letta-ai/letta)
