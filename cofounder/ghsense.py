"""GitHub 感知：增量轮询 org/repo 的 commit 与 PR，规则 triage，产出巡检摘要。

输出（stdout）设计为直接注入 cron job 的 prompt：新事件清单（已分级）+ 相关实体摘要
+ 剩余预算。不消耗任何模型 token —— triage 是纯规则。
"""

import fnmatch
import json

from .common import (ago_iso, cursor_get, cursor_set, db, entity_attrs, gh_json,
                     load_config, now_iso, resolve_entity)
from .wm import budget_remaining

LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
             "uv.lock", "Cargo.lock", "Gemfile.lock", "composer.lock", "go.sum"}
DOC_SUFFIXES = (".md", ".rst", ".txt")


def triage(cfg: dict, files: list, total_changes: int, is_pr: bool) -> tuple:
    """→ (级别, 原因)。级别 ∈ skip | light | deep。规则前置，不靠模型自觉。"""
    rules = (cfg.get("budgets") or {}).get("triage") or {}
    skip_rules = rules.get("skip", ["docs-only", "lockfile", "diff<10"])
    deep_rules = rules.get("deep", ["pr"])

    if is_pr and "pr" in deep_rules:
        return "deep", "PR"
    names = [f.get("filename", "") for f in files]
    if names:
        if "docs-only" in skip_rules and all(
            n.endswith(DOC_SUFFIXES) or n.startswith("docs/") for n in names
        ):
            return "skip", "仅文档"
        if "lockfile" in skip_rules and all(n.rsplit("/", 1)[-1] in LOCKFILES for n in names):
            return "skip", "仅 lockfile"
    for rule in deep_rules:
        if rule.startswith("path:") and any(fnmatch.fnmatch(n, rule[5:]) for n in names):
            return "deep", f"敏感路径 {rule[5:]}"
    for rule in skip_rules:
        if rule.startswith("diff<") and total_changes < int(rule[5:]):
            return "skip", f"改动 <{rule[5:]} 行"
    return "light", "常规提交"


def _repo_projects(conn):
    out = []
    for p in conn.execute("SELECT * FROM entities WHERE kind='project' AND status!='archived'"):
        repo = entity_attrs(p).get("repo")
        if repo:
            out.append((p, repo))
    return out


def cmd_poll(args):
    cfg = load_config()
    conn = db()
    projects = _repo_projects(conn)
    if not projects:
        print("[SILENT] 世界模型中没有带 repo 的项目（先 generate/bootstrap）")
        return
    events = []
    for ent, repo in projects:
        key = f"github:{repo}"
        since = ago_iso(args.since) if getattr(args, "since", None) else (cursor_get(conn, key) or ago_iso("24h"))
        max_ts = since
        try:
            commits = gh_json(f"repos/{repo}/commits?since={since}&per_page=50") or []
        except RuntimeError as e:
            print(f"⚠️ {repo} 拉取失败: {e}")
            continue
        for c in reversed(commits):  # 旧→新
            sha, url = c["sha"], c["html_url"]
            ts = c["commit"]["committer"]["date"]
            max_ts = max(max_ts, ts)
            if conn.execute("SELECT 1 FROM observations WHERE url=?", (url,)).fetchone():
                continue
            detail = gh_json(f"repos/{repo}/commits/{sha}")
            files = detail.get("files", [])
            changes = detail.get("stats", {}).get("total", 0)
            level, why = triage(cfg, files, changes, is_pr=False)
            msg = c["commit"]["message"].splitlines()[0][:120]
            author = (c.get("author") or {}).get("login") or c["commit"]["author"]["name"]
            conn.execute(
                "INSERT INTO observations(entity_id, source, kind, content, url, observed_at) VALUES(?,?,?,?,?,?)",
                (ent["id"], "github", "commit",
                 f"{author}: {msg} (+{detail['stats'].get('additions',0)}/-{detail['stats'].get('deletions',0)}, triage={level})",
                 url, ts),
            )
            if level != "skip":
                events.append(dict(level=level, why=why, repo=repo, project=ent["name"],
                                   kind="commit", ref=sha[:10], author=author, title=msg,
                                   url=url, changes=changes,
                                   files=[f["filename"] for f in files[:20]]))
        try:
            prs = gh_json(f"repos/{repo}/pulls?state=all&sort=updated&direction=desc&per_page=20") or []
        except RuntimeError:
            prs = []
        for pr in prs:
            if pr["updated_at"] <= since:
                continue
            max_ts = max(max_ts, pr["updated_at"])
            url = pr["html_url"]
            marker = f"{url}#{pr['updated_at']}"
            if conn.execute("SELECT 1 FROM observations WHERE url=?", (marker,)).fetchone():
                continue
            level, why = triage(cfg, [], 0, is_pr=True)
            conn.execute(
                "INSERT INTO observations(entity_id, source, kind, content, url, observed_at) VALUES(?,?,?,?,?,?)",
                (ent["id"], "github", "pr",
                 f"PR #{pr['number']} [{pr['state']}] {pr['title'][:120]} by {pr['user']['login']}",
                 marker, pr["updated_at"]),
            )
            events.append(dict(level=level, why=why, repo=repo, project=ent["name"],
                               kind="pr", ref=f"#{pr['number']}", author=pr["user"]["login"],
                               title=pr["title"][:120], url=url, state=pr["state"]))
        cursor_set(conn, key, max_ts)
    conn.commit()

    if not events:
        print("[SILENT] 无新事件")
        return
    shadow = not ((load_config().get("rollout") or {}).get("live"))
    print(f"# GitHub 巡检 {now_iso()}")
    print(f"模式: {'影子（只汇报给创始人私聊，禁止公开回帖）' if shadow else '正式（可回帖）'}"
          f" ｜ 今日实质评论预算剩余: {budget_remaining(conn)}\n")
    for lv in ("deep", "light"):
        batch = [e for e in events if e["level"] == lv]
        if not batch:
            continue
        print(f"## {'深评项' if lv == 'deep' else '轻评项（一句话即可，可合并）'}")
        for e in batch:
            print(f"- [{e['project']}] {e['kind']} {e['ref']} by {e['author']}: {e['title']}")
            print(f"  triage={e['level']}({e['why']}) {e['url']}")
            if e.get("files"):
                print(f"  files: {', '.join(e['files'][:10])}")
    touched = sorted({e["project"] for e in events})
    print("\n# 相关实体世界模型摘要")
    for name in touched:
        ent = resolve_entity(conn, name)
        for a in conn.execute(
            "SELECT * FROM assessments WHERE entity_id=? AND superseded_by IS NULL ORDER BY created_at DESC LIMIT 3",
            (ent["id"],),
        ):
            print(f"- {name} 现行判断: {a['content'][:140]}")
        attrs = entity_attrs(ent)
        if attrs.get("focus"):
            print(f"- {name} 当前焦点: {attrs['focus']}")
