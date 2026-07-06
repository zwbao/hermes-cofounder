"""doctor：全链路体检——founder 卡住时先跑这个。"""

import shutil
import subprocess
import sys

from .common import (CF_HOME, CONFIG_PATH, DB_PATH, HERMES_HOME, REPO_ROOT,
                     SOUL_HARD_LIMIT, SOUL_PATH)


def cmd_outputs(args):
    """影子期日常：一条命令看最新的 cron 巡检/复盘产出（hermes 与寄生形态的目录都扫）。"""
    from .common import CF_HOME
    candidates = list((HERMES_HOME / "cron" / "output").glob("*/*.md")) + \
        list((CF_HOME / "outputs").glob("*.md"))
    files = sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True)[: args.n]
    if not files:
        print(f"还没有产出（{HERMES_HOME / 'cron' / 'output'} 或 {CF_HOME / 'outputs'}）。"
              "常驻在跑吗？（hermes gateway 或 crontab -l 查看受管段）")
        return
    for f in files:
        print(f"\n{'=' * 60}\n📄 {f}（{f.stat().st_size} B）\n{'=' * 60}")
        lines = f.read_text(encoding="utf-8").splitlines()
        print("\n".join(lines[: args.lines]))
        if len(lines) > args.lines:
            print(f"…（共 {len(lines)} 行，完整内容: cat {f}）")


def _check(ok, label, hint=""):
    mark = "✅" if ok else "❌"
    print(f"{mark} {label}" + (f"  → {hint}" if (not ok and hint) else ""))
    return bool(ok)


def cmd_doctor(args):
    ok = True
    print("# cofounder doctor\n")

    ok &= _check(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "需要 ≥3.10")
    try:
        import yaml  # noqa: F401
        ok &= _check(True, "PyYAML")
    except ImportError:
        ok &= _check(False, "PyYAML", "pip install pyyaml（或在仓库根 pip install -e .）")

    gh = shutil.which("gh")
    ok &= _check(gh, "gh CLI", "brew install gh && gh auth login")
    if gh:
        r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
        ok &= _check(r.returncode == 0, "gh 已登录", "gh auth login")

    ok &= _check(CONFIG_PATH.exists(), f"company.yaml（{CONFIG_PATH}）", "python -m cofounder init")
    if CONFIG_PATH.exists():
        from .common import load_config
        cfg = load_config()
        for key in ("north_star", "projects", "roster", "red_lines"):
            ok &= _check(cfg.get(key), f"company.yaml → {key} 已填写", "完成访谈后填写")
        traits = cfg.get("character_traits") or []
        _check(traits, f"character_traits（{len(traits)} 条蒸馏品格）",
               "非阻塞：可先用不变量品格上线，用 onboarding skill 补齐")

    runtime = "claude-code"
    if CONFIG_PATH.exists():
        from .common import load_config
        runtime = (load_config().get("meta") or {}).get("runtime", "claude-code")
    soul_file = SOUL_PATH
    if runtime != "hermes":
        from .runtimes import SOUL_BEGIN, check_binary, soul_target
        soul_file = soul_target(runtime)
        ok &= _check(check_binary(runtime),
                     f"{'claude' if runtime == 'claude-code' else 'codex'} CLI 在 PATH",
                     "安装对应 agent CLI")
    if soul_file.exists():
        text = soul_file.read_text(encoding="utf-8")
        if runtime != "hermes":
            from .runtimes import SOUL_BEGIN, SOUL_END
            has_block = SOUL_BEGIN in text and SOUL_END in text
            ok &= _check(has_block, f"SOUL 受管块（{soul_file}）", "python -m cofounder generate")
            if has_block:  # 只 lint 受管块，不扫用户自己的内容
                text = text.split(SOUL_BEGIN, 1)[1].split(SOUL_END, 1)[0]
        else:
            ok &= _check(len(text) < SOUL_HARD_LIMIT,
                         f"SOUL.md（{len(text)} 字符 < {SOUL_HARD_LIMIT}）", "精简 SOUL")
        from .lint import lint_text
        cfg = None
        if CONFIG_PATH.exists():
            from .common import load_config
            cfg = load_config()
        hits = lint_text(text, cfg)
        ok &= _check(not hits, "SOUL 零点名 lint", f"{len(hits)} 处人名引用，重新蒸馏")
    else:
        ok &= _check(False, f"SOUL（{soul_file}）", "python -m cofounder generate")

    if DB_PATH.exists():
        from .common import db
        conn = db()
        n = conn.execute("SELECT COUNT(*) c FROM entities").fetchone()["c"]
        ok &= _check(n > 0, f"world.db（{n} 个实体）", "python -m cofounder generate")
        stale = conn.execute(
            "SELECT source, updated_at FROM cursors ORDER BY updated_at ASC LIMIT 1"
        ).fetchone()
        if stale:
            print(f"ℹ️ 最旧感知游标：{stale['source']} @ {stale['updated_at']}")
    else:
        ok &= _check(False, "world.db", "python -m cofounder generate")

    if runtime == "hermes":
        jobs_file = HERMES_HOME / "cron" / "jobs.json"
        have_jobs = False
        if jobs_file.exists():
            import json
            raw = json.loads(jobs_file.read_text(encoding="utf-8"))
            items = raw.get("jobs", raw) if isinstance(raw, dict) else raw
            names = {j.get("name") for j in items if isinstance(j, dict)}
            have_jobs = {"cofounder-event-watch", "cofounder-weekly-review"} <= names
        ok &= _check(have_jobs, "cron jobs（event-watch + weekly-review）",
                     "python -m cofounder generate --cron")
        skills_ok = all((HERMES_HOME / "skills" / s / "SKILL.md").exists()
                        for s in ("cofounder-onboarding", "cofounder-world-model", "cofounder-github-review"))
        ok &= _check(skills_ok, "cofounder skills 已安装", "python -m cofounder generate")
        env = HERMES_HOME / ".env"
        _check(env.exists(), "~/.hermes/.env（模型/IM 凭证）", "非阻塞：hermes setup 配置")
    else:
        from .runtimes import CLAUDE_DIR, CRON_BEGIN, JOBS_DIR
        jobs_ok = all((JOBS_DIR / s).exists() for s in ("event-watch.sh", "weekly-review.sh"))
        ok &= _check(jobs_ok, f"job 脚本（{JOBS_DIR}）", "python -m cofounder generate --cron")
        r = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        _check(r.returncode == 0 and CRON_BEGIN in r.stdout,
               "crontab 受管段", "非阻塞：python -m cofounder generate --cron（或手动 crontab）")
        if runtime == "claude-code":
            skills_ok = all((CLAUDE_DIR / "skills" / s / "SKILL.md").exists()
                            for s in ("cofounder-world-model", "cofounder-github-review"))
            ok &= _check(skills_ok, f"skills 已装到 {CLAUDE_DIR / 'skills'}", "python -m cofounder generate")

    upstream_clean = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain", "--untracked-files=no"],
        capture_output=True, text=True,
    ).stdout.strip()
    _check(not upstream_clean, "上游零改动（git status 干净）", "cofounder 分支应只增不改")

    launch = "hermes gateway" if runtime == "hermes" else "cron 已接管（手动试跑：bash ~/.cofounder/jobs/event-watch.sh）"
    print("\n" + (f"🎉 全部通过。常驻：{launch}" if ok else "存在阻塞项，按提示逐项修复。"))
    if not ok:
        raise SystemExit(1)
