"""寄生运行时适配器：把 co-founder 挂到 Claude Code / Codex 上（skill 形态，无需 hermes）。

映射：SOUL → CLAUDE.md / AGENTS.md 受管块（幂等，不碰用户自己的内容）；
skills → ~/.claude/skills/；常驻 cron → OS crontab 调 headless 模式（claude -p / codex exec）。
"""

import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from .common import CF_HOME, REPO_ROOT, SKILLS_SRC_DIR

CLAUDE_DIR = Path(os.environ.get("COFOUNDER_CLAUDE_DIR", str(Path.home() / ".claude")))
CODEX_DIR = Path(os.environ.get("COFOUNDER_CODEX_DIR", str(Path.home() / ".codex")))
JOBS_DIR = CF_HOME / "jobs"
OUT_DIR = CF_HOME / "outputs"

SOUL_BEGIN = "<!-- cofounder:soul:begin (managed by `python -m cofounder generate` — do not edit inside) -->"
SOUL_END = "<!-- cofounder:soul:end -->"
CRON_BEGIN = "# cofounder:begin (managed by cofounder generate --cron)"
CRON_END = "# cofounder:end"


def soul_target(runtime: str) -> Path:
    return (CLAUDE_DIR / "CLAUDE.md") if runtime == "claude-code" else (CODEX_DIR / "AGENTS.md")


def inject_soul_block(target: Path, soul: str) -> None:
    """把 SOUL 写进目标文件的受管块：已有则原位替换，没有则追加，其余内容原样保留。"""
    target.parent.mkdir(parents=True, exist_ok=True)
    block = f"{SOUL_BEGIN}\n{soul.strip()}\n{SOUL_END}"
    if target.exists():
        text = target.read_text(encoding="utf-8")
        if SOUL_BEGIN in text and SOUL_END in text:
            pre, rest = text.split(SOUL_BEGIN, 1)
            post = rest.split(SOUL_END, 1)[1]
            text = pre + block + post
        else:
            text = text.rstrip() + "\n\n" + block + "\n"
    else:
        text = block + "\n"
    target.write_text(text, encoding="utf-8")


def install_skills_claude() -> None:
    dest_root = CLAUDE_DIR / "skills"
    dest_root.mkdir(parents=True, exist_ok=True)
    for src in sorted(SKILLS_SRC_DIR.iterdir()):
        if src.is_dir():
            dest = dest_root / src.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest)
            print(f"✅ skill → {dest}")


def _schedule_to_cron(expr: str) -> str:
    """'every 10m' / 'every 2h' → crontab 五段式；本身是五段式则原样通过。"""
    m = re.fullmatch(r"every (\d+)m", expr.strip())
    if m:
        return f"*/{m.group(1)} * * * *"
    m = re.fullmatch(r"every (\d+)h", expr.strip())
    if m:
        return f"0 */{m.group(1)} * * *"
    if len(expr.split()) == 5:
        return expr.strip()
    raise SystemExit(f"无法把 cadence「{expr}」转成 crontab 表达式（用 every Nm/Nh 或标准五段式）")


def _headless_invoke(runtime: str) -> str:
    if runtime == "claude-code":
        allowed = "Bash(python3 -m cofounder *),Bash(python3 -m cofounder*),Bash(gh *),Read,Grep"
        return f'claude -p "$PROMPT" --allowedTools "{allowed}"'
    return 'codex exec "$PROMPT"'


def write_jobs(cfg: dict, runtime: str) -> list:
    """生成两个可独立运行的 job 脚本（cron 调它们，人也可以手动跑）。"""
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    name = (cfg.get("meta") or {}).get("cofounder_name", "Cofounder")
    py = sys.executable
    invoke = _headless_invoke(runtime)
    protocol_hint = (
        "评审协议：先用文件读取工具读 cofounder/skills/cofounder-github-review/SKILL.md 并严格遵守"
        if runtime == "codex" else
        "严格按 cofounder-github-review skill 的协议执行（已安装在你的 skills 里）"
    )
    review_hint = (
        "复盘协议：先读 cofounder/skills/cofounder-world-model/SKILL.md"
        if runtime == "codex" else
        "按 cofounder-world-model skill 的协议执行"
    )

    event = JOBS_DIR / "event-watch.sh"
    event.write_text(f"""#!/bin/bash
# cofounder event-watch（{runtime} 形态）：GitHub 巡检 → headless agent 评审
set -uo pipefail
cd "{REPO_ROOT}"
DIGEST="$({py} -m cofounder gh poll 2>&1)"
case "$DIGEST" in "[SILENT]"*) exit 0 ;; esac
PROMPT="你是 {name}，本公司的 AI 联合创始人（人格见你的常驻记忆受管块）。
{protocol_hint}。以下是自上次巡检以来的新 GitHub 事件（已按规则 triage）与世界模型摘要：

$DIGEST"
{invoke} | tee "{OUT_DIR}/event-watch-$(date +%Y%m%dT%H%M).md"
""", encoding="utf-8")

    weekly = JOBS_DIR / "weekly-review.sh"
    weekly.write_text(f"""#!/bin/bash
# cofounder weekly-review（{runtime} 形态）：周复盘
set -uo pipefail
cd "{REPO_ROOT}"
BRIEF="$({py} -m cofounder wm brief --window 7d 2>&1)"
PROMPT="你是 {name}。{review_hint}。基于以下世界模型摘要产出本周复盘：按项目（进展/节奏/风险/下周建议），
点名偏离北极星的项目与过载的人，必须包含「上周我的判断哪些被证伪/被采纳」与「有用性记分卡」两节
（如实转述，包括对你不利的数字），并用 python3 -m cofounder wm assess 把复盘结论写回判断层。

$BRIEF"
{invoke} | tee "{OUT_DIR}/weekly-review-$(date +%Y%m%dT%H%M).md"
""", encoding="utf-8")

    for f in (event, weekly):
        f.chmod(f.stat().st_mode | stat.S_IEXEC)
        print(f"✅ job 脚本 → {f}")
    return [event, weekly]


def install_crontab(cfg: dict) -> None:
    """把两个 job 写进用户 crontab 的受管段（幂等替换）。"""
    cadence = cfg.get("cadence") or {}
    lines = [
        CRON_BEGIN,
        f"{_schedule_to_cron(cadence.get('event_watch', 'every 10m'))} /bin/bash {JOBS_DIR}/event-watch.sh >> {OUT_DIR}/cron.log 2>&1",
        f"{_schedule_to_cron(cadence.get('weekly_review', '0 9 * * 1'))} /bin/bash {JOBS_DIR}/weekly-review.sh >> {OUT_DIR}/cron.log 2>&1",
        CRON_END,
    ]
    if os.environ.get("COFOUNDER_SKIP_CRONTAB"):
        print("ℹ️ COFOUNDER_SKIP_CRONTAB 已设：跳过 crontab 安装，手动添加以下行：")
        print("\n".join(lines))
        return
    r = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    current = r.stdout if r.returncode == 0 else ""
    if CRON_BEGIN in current and CRON_END in current:
        pre, rest = current.split(CRON_BEGIN, 1)
        post = rest.split(CRON_END, 1)[1].lstrip("\n")
        current = pre + "\n".join(lines) + "\n" + post
    else:
        current = current.rstrip() + ("\n\n" if current.strip() else "") + "\n".join(lines) + "\n"
    p = subprocess.run(["crontab", "-"], input=current, text=True)
    if p.returncode == 0:
        print("✅ crontab 受管段已安装（crontab -l 查看；卸载：删除 cofounder:begin/end 之间的行）")
    else:
        raise SystemExit("❌ crontab 安装失败，手动添加：\n" + "\n".join(lines))


def check_binary(runtime: str) -> bool:
    return shutil.which("claude" if runtime == "claude-code" else "codex") is not None


def install(cfg: dict, soul: str, with_cron: bool) -> None:
    runtime = (cfg.get("meta") or {}).get("runtime", "claude-code")
    target = soul_target(runtime)
    inject_soul_block(target, soul)
    print(f"✅ SOUL 注入受管块 → {target}")
    if runtime == "claude-code":
        install_skills_claude()
    else:
        print("ℹ️ codex 无 skill 目录：协议以文件形式随仓库分发，job prompt 会指示先读取")
    if not check_binary(runtime):
        print(f"⚠️ 未找到 {'claude' if runtime == 'claude-code' else 'codex'} CLI——job 脚本已生成但无法运行")
    write_jobs(cfg, runtime)
    if with_cron:
        install_crontab(cfg)
    live = (cfg.get("rollout") or {}).get("live")
    if not live:
        print("ℹ️ 影子模式（rollout.live 未开）：评审只落 ~/.cofounder/outputs/，不公开回帖"
          "（github-review 协议会读取此状态）。")
