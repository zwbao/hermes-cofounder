"""共享工具：路径、配置、world.db 连接、gh API 封装。"""

import json
import os
import sqlite3
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent          # …/cofounder
REPO_ROOT = PKG_ROOT.parent                          # hermes-agent 仓库根
TEMPLATES_DIR = PKG_ROOT / "templates"
SKILLS_SRC_DIR = PKG_ROOT / "skills"

HERMES_HOME = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes")))


def _default_cf_home() -> Path:
    """skill 分支默认 ~/.cofounder（runtime 中立）；已有 hermes 形态数据则沿用，不强迁。"""
    neutral = Path.home() / ".cofounder"
    hermes_style = HERMES_HOME / "cofounder"
    if neutral.exists() or not hermes_style.exists():
        return neutral
    return hermes_style


CF_HOME = Path(os.environ.get("COFOUNDER_HOME", str(_default_cf_home())))
CONFIG_PATH = CF_HOME / "company.yaml"
DB_PATH = CF_HOME / "world.db"
SOUL_PATH = HERMES_HOME / "SOUL.md"

SOUL_HARD_LIMIT = 20_000   # hermes load_soul_md 的截断上限
SOUL_SOFT_LIMIT = 18_000   # 留余量


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ago_iso(window: str) -> str:
    """'7d' / '24h' / '30m' → ISO 时间戳。"""
    n, unit = int(window[:-1]), window[-1]
    delta = {"d": timedelta(days=n), "h": timedelta(hours=n), "m": timedelta(minutes=n)}[unit]
    return (datetime.now(timezone.utc) - delta).isoformat(timespec="seconds")


def load_config() -> dict:
    import yaml
    if not CONFIG_PATH.exists():
        sys.exit(f"[cofounder] 找不到 {CONFIG_PATH}\n先运行: python -m cofounder init")
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
    return cfg


def db() -> sqlite3.Connection:
    CF_HOME.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript((TEMPLATES_DIR / "world-model.sql").read_text(encoding="utf-8"))
    return conn


def gh_json(path: str, *args: str):
    """gh api 封装。path 支持带 query string；失败抛 RuntimeError。"""
    cmd = ["gh", "api", path, *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh api 失败: {' '.join(cmd)}\n{r.stderr.strip()}")
    out = r.stdout.strip()
    return json.loads(out) if out else None


def entity_attrs(row) -> dict:
    return json.loads(row["attrs"]) if row["attrs"] else {}


def resolve_entity(conn, name: str):
    row = conn.execute("SELECT * FROM entities WHERE name = ?", (name,)).fetchone()
    if row:
        return row
    return conn.execute(
        "SELECT * FROM entities WHERE aliases LIKE ? OR name LIKE ?",
        (f"%{name}%", f"%{name}%"),
    ).fetchone()


def cursor_get(conn, source: str):
    row = conn.execute("SELECT cursor FROM cursors WHERE source = ?", (source,)).fetchone()
    return row["cursor"] if row else None


def cursor_set(conn, source: str, value: str):
    conn.execute(
        "INSERT INTO cursors(source, cursor, updated_at) VALUES(?,?,?) "
        "ON CONFLICT(source) DO UPDATE SET cursor = excluded.cursor, updated_at = excluded.updated_at",
        (source, value, now_iso()),
    )
