"""世界模型读写：事实（observations）与判断（assessments）分层。"""

import json

from .common import ago_iso, db, entity_attrs, now_iso, resolve_entity


def cmd_upsert(args):
    conn = db()
    row = conn.execute("SELECT id, attrs FROM entities WHERE name = ?", (args.name,)).fetchone()
    attrs = json.loads(args.attrs) if args.attrs else {}
    if row:
        merged = {**(json.loads(row["attrs"]) if row["attrs"] else {}), **attrs}
        conn.execute(
            "UPDATE entities SET attrs=?, status=COALESCE(?,status), aliases=COALESCE(?,aliases), updated_at=? WHERE id=?",
            (json.dumps(merged, ensure_ascii=False), args.status, args.aliases, now_iso(), row["id"]),
        )
        print(f"更新实体 #{row['id']} {args.name}")
    else:
        cur = conn.execute(
            "INSERT INTO entities(kind, name, aliases, attrs, status, updated_at) VALUES(?,?,?,?,?,?)",
            (args.kind, args.name, args.aliases, json.dumps(attrs, ensure_ascii=False),
             args.status or "active", now_iso()),
        )
        print(f"新建实体 #{cur.lastrowid} [{args.kind}] {args.name}")
    conn.commit()


def cmd_log(args):
    conn = db()
    ent = resolve_entity(conn, args.entity)
    if not ent:
        raise SystemExit(f"找不到实体: {args.entity}（先 wm upsert）")
    if args.url:
        dup = conn.execute("SELECT id FROM observations WHERE url = ?", (args.url,)).fetchone()
        if dup:
            print(f"已存在（observation #{dup['id']}），跳过")
            return
    cur = conn.execute(
        "INSERT INTO observations(entity_id, source, kind, content, url, observed_at) VALUES(?,?,?,?,?,?)",
        (ent["id"], args.source, args.kind, args.content, args.url, now_iso()),
    )
    conn.commit()
    print(f"observation #{cur.lastrowid} → {ent['name']}")


def cmd_assess(args):
    conn = db()
    ent = resolve_entity(conn, args.entity)
    if not ent:
        raise SystemExit(f"找不到实体: {args.entity}")
    cur = conn.execute(
        "INSERT INTO assessments(entity_id, kind, content, confidence, based_on, created_at) VALUES(?,?,?,?,?,?)",
        (ent["id"], args.kind, args.content, args.confidence, args.based_on, now_iso()),
    )
    conn.commit()
    print(f"assessment #{cur.lastrowid} → {ent['name']} (confidence={args.confidence})")


def cmd_supersede(args):
    """判断被证伪/更新：老判断指向新判断（或撤回墓碑），历史全留。"""
    conn = db()
    old = conn.execute("SELECT * FROM assessments WHERE id = ?", (args.id,)).fetchone()
    if not old:
        raise SystemExit(f"找不到 assessment #{args.id}")
    if args.with_content:
        cur = conn.execute(
            "INSERT INTO assessments(entity_id, kind, content, confidence, based_on, created_at) VALUES(?,?,?,?,?,?)",
            (old["entity_id"], old["kind"], args.with_content, args.confidence, None, now_iso()),
        )
        new_id = cur.lastrowid
    else:
        cur = conn.execute(
            "INSERT INTO assessments(entity_id, kind, content, created_at) VALUES(?,?,?,?)",
            (old["entity_id"], "retraction", f"撤回 #{args.id}：{args.reason or '被证伪'}", now_iso()),
        )
        new_id = cur.lastrowid
    conn.execute("UPDATE assessments SET superseded_by = ? WHERE id = ?", (new_id, args.id))
    conn.commit()
    print(f"assessment #{args.id} superseded_by #{new_id}")


def cmd_get(args):
    conn = db()
    ent = resolve_entity(conn, args.entity)
    if not ent:
        raise SystemExit(f"找不到实体: {args.entity}")
    print(f"# [{ent['kind']}] {ent['name']}  (status={ent['status']}, updated={ent['updated_at']})")
    attrs = entity_attrs(ent)
    if attrs:
        print("属性:", json.dumps(attrs, ensure_ascii=False))
    last = conn.execute(
        "SELECT MAX(observed_at) m FROM observations WHERE entity_id=?", (ent["id"],)
    ).fetchone()["m"]
    print(f"认知截至: {last or '（无观察记录）'}")
    print("\n## 最近观察（事实）")
    for o in conn.execute(
        "SELECT * FROM observations WHERE entity_id=? ORDER BY observed_at DESC LIMIT ?",
        (ent["id"], args.limit),
    ):
        print(f"- [{o['observed_at']}] ({o['source']}/{o['kind']}) {o['content']}" + (f" <{o['url']}>" if o["url"] else ""))
    print("\n## 现行判断（未被推翻）")
    for a in conn.execute(
        "SELECT * FROM assessments WHERE entity_id=? AND superseded_by IS NULL ORDER BY created_at DESC LIMIT ?",
        (ent["id"], args.limit),
    ):
        conf = f" conf={a['confidence']}" if a["confidence"] is not None else ""
        print(f"- #{a['id']} [{a['created_at']}] ({a['kind']}{conf}) {a['content']}")


def cmd_search(args):
    conn = db()
    q = " ".join(f'"{t}"' for t in args.query.split())  # 短语化，防 FTS5 语法注入
    print(f"## 事实层命中")
    for r in conn.execute(
        "SELECT o.*, e.name FROM observations_fts f JOIN observations o ON o.id=f.rowid "
        "JOIN entities e ON e.id=o.entity_id WHERE observations_fts MATCH ? ORDER BY o.observed_at DESC LIMIT 15",
        (q,),
    ):
        print(f"- [{r['observed_at']}] {r['name']}: {r['content'][:160]}")
    print(f"\n## 判断层命中")
    for r in conn.execute(
        "SELECT a.*, e.name FROM assessments_fts f JOIN assessments a ON a.id=f.rowid "
        "JOIN entities e ON e.id=a.entity_id WHERE assessments_fts MATCH ? ORDER BY a.created_at DESC LIMIT 15",
        (q,),
    ):
        dead = f"（已被 #{r['superseded_by']} 推翻）" if r["superseded_by"] else ""
        print(f"- #{r['id']} [{r['created_at']}] {r['name']}: {r['content'][:160]}{dead}")


def cmd_brief(args):
    """世界模型摘要——喂给 cron prompt 或人看。含校准素材（本窗口被推翻的判断）。"""
    conn = db()
    since = ago_iso(args.window)
    print(f"# 世界模型摘要（窗口 {args.window}，截至 {now_iso()}）\n")
    print("## 项目")
    for p in conn.execute("SELECT * FROM entities WHERE kind='project' AND status!='archived'"):
        n = conn.execute(
            "SELECT COUNT(*) c, MAX(observed_at) m FROM observations WHERE entity_id=? AND observed_at>=?",
            (p["id"], since),
        ).fetchone()
        stale = "" if n["c"] else " ⚠️窗口内零活动"
        print(f"### {p['name']}（{n['c']} 条新观察，最近 {n['m'] or '—'}）{stale}")
        for o in conn.execute(
            "SELECT * FROM observations WHERE entity_id=? AND observed_at>=? ORDER BY observed_at DESC LIMIT 8",
            (p["id"], since),
        ):
            print(f"- ({o['kind']}) {o['content'][:120]}")
        for a in conn.execute(
            "SELECT * FROM assessments WHERE entity_id=? AND superseded_by IS NULL ORDER BY created_at DESC LIMIT 3",
            (p["id"],),
        ):
            print(f"- 💭现行判断 #{a['id']}: {a['content'][:120]}")
    print("\n## 人（窗口内活动量）")
    for h in conn.execute(
        "SELECT e.name, COUNT(o.id) c FROM entities e LEFT JOIN observations o "
        "ON o.entity_id=e.id AND o.observed_at>=? WHERE e.kind='person' GROUP BY e.id ORDER BY c DESC",
        (since,),
    ):
        print(f"- {h['name']}: {h['c']} 条")
    print("\n## 校准素材：窗口内被推翻的判断（周复盘必须引用）")
    rows = conn.execute(
        "SELECT a.*, e.name, n.content newc FROM assessments a JOIN entities e ON e.id=a.entity_id "
        "LEFT JOIN assessments n ON n.id=a.superseded_by "
        "WHERE a.superseded_by IS NOT NULL AND n.created_at>=?",
        (since,),
    ).fetchall()
    if rows:
        for r in rows:
            print(f"- #{r['id']} {r['name']}「{r['content'][:100]}」→ 推翻为「{(r['newc'] or '')[:100]}」")
    else:
        print("-（无——如果连续多周为无，校准回路可能没在跑，检查反馈是否回流）")
    print(f"\n## 今日评论预算剩余: {budget_remaining(conn)}")
    print()
    print(scorecard_text(conn, "28d"))


def budget_remaining(conn) -> int:
    from .common import load_config
    limit = (load_config().get("budgets") or {}).get("daily_substantive_comments", 5)
    day = now_iso()[:10]
    row = conn.execute(
        "SELECT count FROM budget_ledger WHERE day=? AND kind='substantive_comment'", (day,)
    ).fetchone()
    return max(0, limit - (row["count"] if row else 0))


def cmd_feedback(args):
    """创始人的 10 秒校准动作：给某条判断打 verdict。wrong 会自动推翻留痕。"""
    conn = db()
    a = conn.execute("SELECT * FROM assessments WHERE id = ?", (args.assessment_id,)).fetchone()
    if not a:
        raise SystemExit(f"找不到 assessment #{args.assessment_id}（wm get <实体> 查看编号）")
    conn.execute(
        "INSERT INTO feedback(assessment_id, verdict, note, created_at) VALUES(?,?,?,?)",
        (args.assessment_id, args.verdict, args.note, now_iso()),
    )
    if args.verdict == "wrong" and a["superseded_by"] is None:
        cur = conn.execute(
            "INSERT INTO assessments(entity_id, kind, content, created_at) VALUES(?,?,?,?)",
            (a["entity_id"], "retraction",
             f"撤回 #{args.assessment_id}：创始人反馈判断有误" + (f"（{args.note}）" if args.note else ""),
             now_iso()),
        )
        conn.execute("UPDATE assessments SET superseded_by=? WHERE id=?", (cur.lastrowid, args.assessment_id))
        print(f"已推翻 #{args.assessment_id}（留痕 #{cur.lastrowid}），周复盘会自动引用")
    conn.commit()
    print(f"反馈已记录：#{args.assessment_id} → {args.verdict}")


def scorecard_text(conn, window: str) -> str:
    """产品有用性记分卡——「对 founder 真的有用吗」的可测量回答。"""
    since = ago_iso(window)
    q = lambda sql, *p: conn.execute(sql, p).fetchone()[0]
    reviews = q("SELECT COUNT(*) FROM assessments WHERE kind='review' AND created_at>=?", since)
    dissents = q("SELECT COUNT(*) FROM assessments WHERE kind='dissent' AND created_at>=?", since)
    superseded = q(
        "SELECT COUNT(*) FROM assessments a JOIN assessments n ON n.id=a.superseded_by WHERE n.created_at>=?",
        since)
    fb = {r["verdict"]: r["c"] for r in conn.execute(
        "SELECT verdict, COUNT(*) c FROM feedback WHERE created_at>=? GROUP BY verdict", (since,))}
    useful, noise, wrong, changed = (fb.get(k, 0) for k in ("useful", "noise", "wrong", "changed"))
    rated = useful + noise + wrong + changed
    rate = (useful + changed) / rated if rated else None
    lines = [f"## 有用性记分卡（{window}）",
             f"- 判断产出：review {reviews} 条 / 异议 {dissents} 条 / 被证伪 {superseded} 条",
             f"- 创始人评分：有用 {useful} / 废话 {noise} / 看错 {wrong} / **改变决策 {changed}**"
             + (f"（有用率 {rate:.0%}）" if rate is not None else "（尚无评分——影子期请每天 feedback）")]
    if rated >= 10 and rate is not None:
        ok_rate = rate >= 0.7
        lines.append(f"- 影子期出口（≥10 评分且有用率 ≥70%）：{'✅ 达标，可正式上线' if ok_rate else '❌ 未达标，回炉校准'}")
    else:
        lines.append(f"- 影子期出口：评分数 {rated}/10，继续积累")
    lines.append(f"- 核心命题（4 周内 ≥1 次异议改变真实决策）：{'✅ 已验证' if changed else '⏳ 未发生——若持续 4 周为零，诚实面对：要么校准，要么承认命题不成立'}")
    return "\n".join(lines)


def cmd_scorecard(args):
    print(scorecard_text(db(), args.window))


def cmd_budget(args):
    conn = db()
    if args.spend:
        day = now_iso()[:10]
        conn.execute(
            "INSERT INTO budget_ledger(day, kind, count) VALUES(?, 'substantive_comment', ?) "
            "ON CONFLICT(day, kind) DO UPDATE SET count = count + ?",
            (day, args.spend, args.spend),
        )
        conn.commit()
    print(f"今日实质评论预算剩余: {budget_remaining(conn)}")
