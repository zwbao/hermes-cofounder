"""零点名 lint：确保 SOUL 与产出不引用名人（DNA 是训练材料，不是台词）。"""

import re
import sys

# 内置常见建设者名单（中英）。company.yaml 的 dna_sources[].name 会追加进来。
BUILTIN_NAMES = [
    "Elon Musk", "Musk", "Steve Jobs", "Jobs", "Jeff Bezos", "Bezos", "Sam Altman",
    "Altman", "Paul Graham", "Naval", "Vitalik", "Buterin", "Peter Thiel", "Thiel",
    "Zuckerberg", "Jensen Huang", "Hastings", "Hassabis", "Afeyan", "Chouinard",
    "Koller", "Collison", "Balaji", "Delangue", "Patrick Hsu", "Wojcicki",
    "马斯克", "乔布斯", "贝索斯", "奥特曼", "扎克伯格", "黄仁勋", "张一鸣", "王兴",
    "雷军", "马云", "马化腾", "任正非", "稻盛和夫", "巴菲特", "查理·芒格", "芒格",
]


def name_patterns(cfg: dict | None) -> list:
    names = list(BUILTIN_NAMES)
    for s in (cfg or {}).get("dna_sources") or []:
        if isinstance(s, dict) and s.get("name"):
            names.append(s["name"])
    pats = []
    for n in sorted(set(names), key=len, reverse=True):
        if re.search(r"[一-鿿]", n):
            pats.append(re.compile(re.escape(n)))
        else:
            pats.append(re.compile(rf"\b{re.escape(n)}\b", re.IGNORECASE))
    return pats


def lint_text(text: str, cfg: dict | None = None) -> list:
    hits = []
    patterns = name_patterns(cfg)
    for i, line in enumerate(text.splitlines(), 1):
        for pat in patterns:
            m = pat.search(line)
            if m:
                hits.append((i, m.group(0), line.strip()[:100]))
    return hits


def cmd_lint(args):
    from .common import load_config, CONFIG_PATH
    cfg = load_config() if CONFIG_PATH.exists() else None
    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    hits = lint_text(text, cfg)
    if hits:
        print(f"❌ 零点名 lint 失败：{len(hits)} 处命中")
        for ln, name, ctx in hits[:30]:
            print(f"  L{ln}: 「{name}」 … {ctx}")
        raise SystemExit(1)
    print("✅ 零点名 lint 通过")
