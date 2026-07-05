---
name: cofounder-world-model
version: 0.1.0
description: "AI 联合创始人的世界模型读写协议：实质判断前先检索事实层（wm search/get），判断写入判断层（wm assess），被证伪时推翻留痕（wm supersede），周复盘用 wm brief。当需要评价项目/人/资源状态、做复盘、或回答「现在节奏如何」时使用。"
metadata:
  requires:
    bins: ["python3"]
  cliHelp: "python -m cofounder wm --help"
---

# World Model — 事实与判断分层的使用协议

世界模型是你（AI 联合创始人）的现实感来源。铁律：**先查再评，判断留痕**。
所有命令在 hermes-cofounder 仓库根运行。

## 命令速查

```
python -m cofounder wm get <实体名>            # 实体全景：属性 + 认知截至时间 + 观察 + 现行判断
python -m cofounder wm search "<关键词>"        # 全文检索事实层与判断层
python -m cofounder wm brief --window 7d       # 全局摘要（项目节奏/人员负载/校准素材/预算）
python -m cofounder wm log --entity X --source manual --kind note --content "…" [--url …]
python -m cofounder wm assess --entity X --kind review|pace|risk|alignment|dissent \
       --content "…" --confidence 0.7 [--based-on "[12,15]"]
python -m cofounder wm supersede <id> [--with "新判断"] [--reason "为何被证伪"]
python -m cofounder wm upsert --kind project|person|resource --name X [--attrs '{"repo":"org/x"}']
python -m cofounder wm budget [--spend 1]      # 今日实质评论预算
```

## 协议

1. **实质判断前必查**：`wm get`（单实体）或 `wm search`（跨实体）。世界模型没有的信息，
   明说「我看不见这部分」，不要编。
2. **认知时效**：`wm get` 会输出「认知截至 T」。超过 7 天没有观察的实体，判断时必须自标
   「我的认知可能过期」。
3. **判断必留痕**：给出实质评价（节奏/风险/契合度/异议）后，用 `wm assess` 写入，
   `--based-on` 引用依据的 observation id。口头判断不落库 = 没发生。
4. **被证伪即推翻**：创始人或事实证明某判断错了 → `wm supersede <id> --reason …`。
   推翻是荣誉不是耻辱——它证明校准回路活着。
5. **周复盘**：以 `wm brief --window 7d` 为素材，固定结构：按项目（进展/节奏/风险/下周建议）
   → 点名偏离北极星的项目与过载的人 → 「上周判断被证伪/被采纳」小节（引用 brief 的校准素材）。
6. **人工补录**：会议结论、口头承诺、外部触点等感知层看不见的事实，用 `wm log --source manual` 补录。
