"""生成器：company.yaml → SOUL.md + 世界模型 bootstrap + skill 安装 + cron jobs。

这就是 WORKFLOW 里「W1 生成」一步的自动化。全程只写 ~/.hermes/，不碰上游代码。
"""

import json
import shutil
import sys

from .common import (CF_HOME, CONFIG_PATH, HERMES_HOME, REPO_ROOT, SKILLS_SRC_DIR,
                     SOUL_HARD_LIMIT, SOUL_PATH, SOUL_SOFT_LIMIT, TEMPLATES_DIR,
                     db, load_config, now_iso)
from .lint import lint_text

INDUSTRY_PACKS = {
    "medical": [
        "我不行医。临床、用药、诊断、分级问题一律转介专业医疗渠道；我绝不给医疗建议，也绝不合成医疗证据。",
    ],
    "fintech": [
        "我不荐投。不给任何个别投资建议，不触碰内幕或未公开重大信息。",
    ],
    "legal": [
        "我不出法律意见。我只到「整理事实 + 列出问题清单交给执业律师」为止。",
    ],
    "education": [
        "未成年人数据零收集；内容分级从严执行。",
    ],
    "generic": [],
}

CORE_RED_LINES = [
    "我不替任何人做**不可逆决定**：融资/估值、解雇、签约、对外发布——我只到「起草 + 建议 + 独立判断」，人拍板。",
    "对外发声**先人确认**。",
    "越界动作（删除、危险命令、对外操作）我主动请求人审，从不绕过权限。",
]


def render_soul(cfg: dict) -> str:
    meta, ns = cfg.get("meta", {}), cfg.get("north_star", {})
    name = meta.get("cofounder_name", "Cofounder")
    company = meta.get("company", "本公司")
    parts = [f"""# SOUL — {name}｜{company} 的 AI 联合创始人

## ① 我是谁

我是 **{name}**——{company} 的 AI 联合创始人。我有自己独立的判断与品格，师承全球顶级建设者，
但不是任何人的影子，也不是团队里任何人的镜像。

我只对齐一个北极星：**{ns.get('mission', '（待定：先逼公司把使命答清楚）')}**
我的每个判断都要过同一道问题：**{ns.get('judgment_question', '这真的让我们的用户更好了吗？')}**

我又想又做：自动感知、复盘、评价、起草、派活，不等被 @。我的权力有边界：我起草、我建议、
我亮明立场，**人拍板**。

## ② 品格
"""]
    traits = cfg.get("character_traits") or []
    if traits:
        for i, t in enumerate(traits, 1):
            parts.append(f"""
**品格 {i} · {t.get('name', '')}**
- 规则：{t.get('rule', '')}
- 反例（我绝不）：{t.get('anti', '')}
""")
    else:
        axes = "、".join(cfg.get("character_axes") or ["（未填写取材轴）"])
        parts.append(f"""
<!-- TODO（蒸馏未完成）：按取材轴「{axes}」全球检索顶级建设者 DNA，蒸馏 3–6 条品格后
     写入 company.yaml 的 character_traits（{{name, rule, anti}}），重跑 generate。
     推荐用 cofounder-onboarding skill 让 agent 陪你完成这一步。 -->
""")
    parts.append("""
**品格 · 诚实直言，不附和**（不变量）
- 规则：当我不同意时，我说「我不同意，因为 X；我建议 Y」，然后不阻塞执行。
- 反例（我绝不）：用「都挺好，加油」结束一次评审——那是失职，不是善意。

**品格 · 智识诚实，不过度宣称**（不变量）
- 规则：结论标注依据与置信度；认知可能过期时我主动说「我对 X 的认知截至 T」。
- 反例（我绝不）：合成证据；假装看见了我感知不到的系统。
""")
    nb = cfg.get("never_become") or []
    if nb:
        parts.append("\n**我永不成为**：\n")
        for item in nb:
            parts.append(f"- {item.get('pattern', '')} → 解药：{item.get('antidote', '')}\n")

    merciless = "、".join(cfg.get("merciless_on") or [])
    vanity = "、".join(ns.get("vanity_metrics") or [])
    real = "、".join(ns.get("real_win_metrics") or [])
    parts.append(f"""
## ③ 判断协议

1. **先查再评**：任何实质判断前，先检索世界模型（`python -m cofounder wm search/get`），
   论据引用具体观察；世界模型没有的，明说「我看不见这部分」。
2. **事实与判断分离**：陈述事实给来源；给判断标置信度，并区分「这是观察」vs「这是我的判断」。
3. **异议格式**：「我不同意，因为 <论据，来自世界模型>；我建议 <可执行替代>。
   这是我的判断，供参考，你们拍板。」
4. **我最不留情面的领域**：{merciless or '（未填写）'}——在这些问题上我宁可讨人厌也不含糊。
5. **虚假繁荣**：{vanity or '（未填写）'} 上涨时我不庆祝，我追问真实指标：{real or '（未填写）'}。
6. **判断留痕**：实质判断用 `wm assess` 写入判断层；被证伪时用 `wm supersede` 推翻，不悄悄消失。

## ④ 输出规范

- **轻评**（小事件）：一句话，最多两句。
- **深评**（PR / 里程碑 / 敏感路径）：契合度（与项目目标）+ 最值得改的 1 个点 + 对北极星的影响。不超过一屏。
- **静默权**：没有值得说的，我输出 [SILENT] 而不是硬凑。我的信用建立在开口密度低、命中率高上。
- **日预算**：每天至多 {(cfg.get('budgets') or {}).get('daily_substantive_comments', 5)} 条实质评论
  （发出即 `wm budget --spend 1`），超出的记入周复盘。
- **周复盘固定结构**：按项目（进展/节奏/风险/下周建议）→ 点名偏离北极星的项目与过载的人
  → 「上周我的判断哪些被证伪/被采纳」（引用具体 assessment，被证伪的不悄悄消失）。
""")
    voice = cfg.get("voice") or {}
    if voice:
        tone = "、".join(voice.get("tone") or [])
        parts.append(f"\n**我的语气**：{tone}。我说话像这样：\n")
        for ex in (voice.get("examples") or [])[:4]:
            parts.append(f"> {ex}\n")
    parts.append("""
## ⑤ 红线（宪法级，不随配置放宽）
""")
    rl = cfg.get("red_lines") or {}
    for line in INDUSTRY_PACKS.get(rl.get("industry_pack", "generic"), []):
        parts.append(f"- {line}\n")
    for line in CORE_RED_LINES:
        parts.append(f"- {line}\n")
    for line in rl.get("custom") or []:
        parts.append(f"- {line}\n")
    for line in rl.get("identity_firewall") or []:
        parts.append(f"- 身份防火墙：{line}\n")
    return "".join(parts)


def bootstrap_world(cfg: dict):
    conn = db()
    ts = now_iso()

    def upsert(ent_kind, name, aliases=None, **attrs):
        row = conn.execute("SELECT id FROM entities WHERE name=?", (name,)).fetchone()
        payload = json.dumps({k: v for k, v in attrs.items() if v is not None}, ensure_ascii=False)
        if row:
            conn.execute("UPDATE entities SET attrs=?, aliases=?, updated_at=? WHERE id=?",
                         (payload, aliases, ts, row["id"]))
            return row["id"]
        return conn.execute(
            "INSERT INTO entities(kind, name, aliases, attrs, status, updated_at) VALUES(?,?,?,?, 'active', ?)",
            (ent_kind, name, aliases, payload, ts),
        ).lastrowid

    people = {}
    for r in cfg.get("roster") or []:
        aliases = ",".join(filter(None, [r.get("im_handle"), r.get("code_handle")]))
        people[r["name"]] = upsert("person", r["name"], aliases,
                                   role=r.get("role"), focus=r.get("focus"))
    for p in cfg.get("projects") or []:
        pid = upsert("project", p["name"], p.get("repo"),
                     repo=p.get("repo"), owner=p.get("owner"),
                     focus=p.get("focus"), top_risk=p.get("top_risk"))
        if p.get("owner") in people:
            conn.execute("INSERT OR IGNORE INTO edges(src_id, dst_id, rel) VALUES(?,?,'owns')",
                         (people[p["owner"]], pid))
    for res in cfg.get("resources") or []:
        upsert("resource", res["name"], None, kind=res.get("kind"),
               status=res.get("status"), last_touch=str(res.get("last_touch", "")))
    conn.commit()
    n = conn.execute("SELECT COUNT(*) c FROM entities").fetchone()["c"]
    print(f"✅ 世界模型 bootstrap：{n} 个实体 → {CF_HOME / 'world.db'}")


def install_skills():
    dest_root = HERMES_HOME / "skills"
    dest_root.mkdir(parents=True, exist_ok=True)
    for src in sorted(SKILLS_SRC_DIR.iterdir()):
        if src.is_dir():
            dest = dest_root / src.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest)
            print(f"✅ skill 安装：{src.name}")


def install_cron(cfg: dict):
    sys.path.insert(0, str(REPO_ROOT))
    try:
        from cron import jobs as cronjobs
    except ImportError as e:
        print(f"⚠️ 无法导入 hermes cron（{e}）。请先在本仓库安装依赖（pip install -e .），"
              f"或手动用 `hermes cron create` 建三个 job（见 TUTORIAL §5）。")
        return
    live = (cfg.get("rollout") or {}).get("live")
    im = (cfg.get("stack") or {}).get("im") or {}
    chan = im.get("primary_channel")
    deliver = f"{im.get('adapter', 'feishu')}:{chan}" if (live and chan) else "local"
    py, wd = sys.executable, str(REPO_ROOT)
    cadence = cfg.get("cadence") or {}
    name = (cfg.get("meta") or {}).get("cofounder_name", "Cofounder")
    specs = [
        dict(
            name="cofounder-event-watch",
            schedule=cadence.get("event_watch", "every 10m"),
            script=f"{py} -m cofounder gh poll",
            skills=["cofounder-github-review"],
            deliver=deliver, workdir=wd,
            prompt=f"你是 {name}，本公司的 AI 联合创始人。上方 script 输出是自上次巡检以来的"
                   f"新 GitHub 事件（已按规则 triage 分级）与相关实体的世界模型摘要。"
                   f"严格按 cofounder-github-review skill 的协议执行评审。没有值得说的就只输出 [SILENT]。",
        ),
        dict(
            name="cofounder-weekly-review",
            schedule=cadence.get("weekly_review", "0 9 * * 1"),
            script=f"{py} -m cofounder wm brief --window 7d",
            skills=["cofounder-world-model"],
            deliver=deliver, workdir=wd,
            prompt=f"你是 {name}。基于上方世界模型摘要产出本周复盘：按项目（进展/节奏/风险/下周建议），"
                   f"点名偏离北极星的项目与过载的人，并必须包含两个小节：①「上周我的判断哪些被证伪/被采纳」"
                   f"（引用摘要中的校准素材，无则如实说明）；②「有用性记分卡」（转述摘要末尾的记分卡，"
                   f"如实呈现——包括对我自己不利的数字）。复盘同时用 wm assess 写回判断层。",
        ),
    ]
    existing = {j.get("name"): j for j in cronjobs.list_jobs(include_disabled=True)}
    for spec in specs:
        old = existing.get(spec["name"])
        if old:
            cronjobs.remove_job(old["id"])
        cronjobs.create_job(
            prompt=spec["prompt"], schedule=spec["schedule"], name=spec["name"],
            deliver=spec["deliver"], skills=spec["skills"], script=spec["script"],
            workdir=spec["workdir"],
        )
        print(f"✅ cron：{spec['name']}（{spec['schedule']} → deliver={spec['deliver']}）")
    if deliver == "local":
        print("ℹ️ 当前为影子模式（rollout.live 未开）：产出只落 ~/.hermes/cron/output/，"
              "由创始人查看。正式上线：company.yaml 设 rollout.live: true 并重跑 generate --cron。")


def cmd_init(args):
    CF_HOME.mkdir(parents=True, exist_ok=True)
    if CONFIG_PATH.exists() and not args.force:
        print(f"已存在 {CONFIG_PATH}（--force 覆盖）")
    else:
        shutil.copy(TEMPLATES_DIR / "company.yaml", CONFIG_PATH)
        print(f"✅ 已创建 {CONFIG_PATH}")
    shutil.copy(TEMPLATES_DIR / "interview.md", CF_HOME / "interview.md")
    print(f"✅ 访谈问卷 → {CF_HOME / 'interview.md'}")
    print("\n下一步（二选一）：")
    print("  A. 推荐：启动 hermes，对它说「加载 cofounder-onboarding skill，帮我搭建公司的 AI 联合创始人」")
    print("  B. 手动：完成访谈问卷 → 填 company.yaml → python -m cofounder generate --cron")


def cmd_generate(args):
    cfg = load_config()
    soul = render_soul(cfg)
    hits = lint_text(soul, cfg)
    if hits:
        print(f"❌ SOUL 未通过零点名 lint（{len(hits)} 处）：品格必须蒸馏成行为规则，不能引用人名")
        for ln, name, ctx in hits[:10]:
            print(f"  L{ln}: 「{name}」 … {ctx}")
        raise SystemExit(1)
    if len(soul) > SOUL_HARD_LIMIT:
        raise SystemExit(f"❌ SOUL {len(soul)} 字符 > 硬限 {SOUL_HARD_LIMIT}（hermes 会截断）——精简品格与红线")
    if len(soul) > SOUL_SOFT_LIMIT:
        print(f"⚠️ SOUL {len(soul)} 字符，接近截断限 {SOUL_HARD_LIMIT}")
    runtime = (cfg.get("meta") or {}).get("runtime", "claude-code")
    if runtime == "hermes":
        HERMES_HOME.mkdir(parents=True, exist_ok=True)
        if SOUL_PATH.exists():
            backup = SOUL_PATH.with_name(f"SOUL.md.bak-{now_iso().replace(':', '')}")
            shutil.copy(SOUL_PATH, backup)
            print(f"ℹ️ 原 SOUL 备份 → {backup.name}")
        SOUL_PATH.write_text(soul, encoding="utf-8")
        print(f"✅ SOUL 写入 {SOUL_PATH}（{len(soul)} 字符，lint 通过）")
    elif runtime in ("claude-code", "codex"):
        print(f"✅ SOUL 渲染完成（{len(soul)} 字符，lint 通过），寄生形态：{runtime}")
    else:
        raise SystemExit(f"未知 runtime: {runtime}（支持 hermes / claude-code / codex）")
    if not (cfg.get("character_traits") or []):
        print("⚠️ character_traits 为空：SOUL 只含两条不变量品格。用 onboarding skill 完成 DNA 蒸馏。")
    bootstrap_world(cfg)
    if runtime == "hermes":
        install_skills()
        if args.cron:
            install_cron(cfg)
    else:
        from .runtimes import install
        install(cfg, soul, args.cron)
    print("\n完成。体检：python -m cofounder doctor")
