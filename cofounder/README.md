# Cofounder — 在 hermes-agent 上搭建你公司的 AI 联合创始人

> 本目录是 `cofounder` 分支对上游 hermes-agent 的**全部**新增内容——只增不改，
> 上游 `git status` 永远干净，随时 `git pull` 跟进上游。

**想直接开始？读 [TUTORIAL.md](TUTORIAL.md)。**

## 这是什么

一个开放范式 + 工具包：任何公司填五个输入（北极星 / 人格取材轴 / 名册 / 工具栈 / 红线），
就能生成一个属于自己的 AI 联合创始人——有独立人格、常驻世界模型、自动评审与复盘、
敢反对、有校准回路、权力有边界。

## 目录

```
cofounder/
├─ TUTORIAL.md        # 从零到上线的完整教程（从这里开始）
├─ docs/
│   ├─ PARADIGM.md    # 范式规范：六层架构 + 两个社会机制 + 反模式清单
│   ├─ WORKFLOW.md    # 方法论全景：Day 0 访谈 → 影子期 → 永续校准
│   └─ RELATED-WORK.md# 组件↔开源先例映射（STORM/pr-agent/Graphiti/characterfile）
├─ templates/         # company.yaml / 访谈问卷 / SOUL 模板 / 世界模型 schema
├─ examples/          # 填好的完整示例配置（看 character_traits 的合格写法）
├─ skills/            # 四个 hermes skill：
│   ├─ cofounder-onboarding      # 对话式搭建（agent 访谈你并生成一切）
│   ├─ cofounder-dna-distill     # DNA 检索与品格蒸馏（STORM 式四段协议）
│   ├─ cofounder-world-model     # 世界模型读写协议（先查再评、判断留痕）
│   └─ cofounder-github-review   # GitHub 评审协议（影子模式、日预算、静默权）
├─ __main__.py 等     # cofounder CLI（python -m cofounder --help）
└─ templates/world-model.sql     # 事实/判断分离的世界模型 schema
```

## CLI 速查

```bash
python -m cofounder init              # 初始化配置骨架 + 访谈问卷
python -m cofounder generate --cron   # company.yaml → SOUL + 世界模型 + skills + cron
python -m cofounder doctor            # 全链路体检
python -m cofounder gh poll [--since 7d]   # GitHub 增量巡检（规则 triage，零 token）
python -m cofounder outputs           # 查看最新巡检/复盘产出
python -m cofounder feedback <id> useful|noise|wrong|changed   # 创始人 10 秒校准
python -m cofounder scorecard         # 有用性记分卡（影子期出口 + 核心命题验证）
python -m cofounder wm get|search|brief|log|assess|supersede|budget …   # 世界模型
python -m cofounder lint <file|->     # 零点名检查
```

## 与上游的关系

- 全部能力挂在 stock hermes 扩展点：`~/.hermes/SOUL.md` 注入、skill 机制、
  cron 的 `script:` 注入、gateway 平台适配器、审批白名单；
- 不修改上游任何文件；`doctor` 会验证这一点；
- 上游演进（新平台、新模型路由）自动惠及本分支。
