"""cofounder CLI 入口：python -m cofounder <command>"""

import argparse


def main():
    p = argparse.ArgumentParser(
        prog="python -m cofounder",
        description="Cofounder — 在 hermes-agent 上搭建你公司的 AI 联合创始人（教程见 cofounder/TUTORIAL.md）",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init", help="初始化 ~/.hermes/cofounder/（company.yaml + 访谈问卷）")
    sp.add_argument("--force", action="store_true")

    sp = sub.add_parser("generate", help="company.yaml → SOUL + 世界模型 + skills（+ cron）")
    sp.add_argument("--cron", action="store_true", help="同时安装/更新 cron jobs")

    sub.add_parser("doctor", help="全链路体检")

    sp = sub.add_parser("lint", help="零点名检查")
    sp.add_argument("file", help="文件路径，- 表示 stdin")

    gh = sub.add_parser("gh", help="GitHub 感知")
    ghs = gh.add_subparsers(dest="ghcmd", required=True)
    sp = ghs.add_parser("poll", help="增量巡检 org/repo，输出已 triage 的事件摘要")
    sp.add_argument("--since", help="覆盖游标回看窗口，如 7d（首跑/演示用）")

    sp = sub.add_parser("feedback", help="创始人 10 秒校准：给某条判断打分")
    sp.add_argument("assessment_id", type=int)
    sp.add_argument("verdict", choices=["useful", "noise", "wrong", "changed"],
                    help="useful=有用 noise=废话 wrong=看错(自动推翻) changed=改变了一个真实决策")
    sp.add_argument("--note")

    sp = sub.add_parser("scorecard", help="有用性记分卡（影子期出口判定 + 核心命题验证）")
    sp.add_argument("--window", default="28d")

    sp = sub.add_parser("outputs", help="查看最新的 cron 巡检/复盘产出")
    sp.add_argument("-n", type=int, default=3)
    sp.add_argument("--lines", type=int, default=25)

    wm = sub.add_parser("wm", help="世界模型")
    wms = wm.add_subparsers(dest="wmcmd", required=True)

    sp = wms.add_parser("upsert", help="建/更实体")
    sp.add_argument("--kind", required=True, choices=["project", "person", "resource"])
    sp.add_argument("--name", required=True)
    sp.add_argument("--aliases")
    sp.add_argument("--attrs", help="JSON")
    sp.add_argument("--status")

    sp = wms.add_parser("log", help="追加观察（事实）")
    sp.add_argument("--entity", required=True)
    sp.add_argument("--source", default="manual")
    sp.add_argument("--kind", default="note")
    sp.add_argument("--content", required=True)
    sp.add_argument("--url")

    sp = wms.add_parser("assess", help="追加判断")
    sp.add_argument("--entity", required=True)
    sp.add_argument("--kind", default="review")
    sp.add_argument("--content", required=True)
    sp.add_argument("--confidence", type=float, default=0.7)
    sp.add_argument("--based-on", dest="based_on", help="依据的 observation ids（JSON 数组）")

    sp = wms.add_parser("supersede", help="推翻判断（历史留痕）")
    sp.add_argument("id", type=int)
    sp.add_argument("--with", dest="with_content", help="新判断内容（缺省则为撤回）")
    sp.add_argument("--confidence", type=float, default=0.7)
    sp.add_argument("--reason")

    sp = wms.add_parser("get", help="实体全景")
    sp.add_argument("entity")
    sp.add_argument("--limit", type=int, default=10)

    sp = wms.add_parser("search", help="全文检索（事实 + 判断）")
    sp.add_argument("query")

    sp = wms.add_parser("brief", help="世界模型摘要（含校准素材）")
    sp.add_argument("--window", default="7d")

    sp = wms.add_parser("budget", help="今日评论预算")
    sp.add_argument("--spend", type=int, default=0)

    args = p.parse_args()

    if args.cmd == "init":
        from .generate import cmd_init; cmd_init(args)
    elif args.cmd == "generate":
        from .generate import cmd_generate; cmd_generate(args)
    elif args.cmd == "doctor":
        from .doctor import cmd_doctor; cmd_doctor(args)
    elif args.cmd == "lint":
        from .lint import cmd_lint; cmd_lint(args)
    elif args.cmd == "gh":
        from .ghsense import cmd_poll; cmd_poll(args)
    elif args.cmd == "feedback":
        from .wm import cmd_feedback; cmd_feedback(args)
    elif args.cmd == "scorecard":
        from .wm import cmd_scorecard; cmd_scorecard(args)
    elif args.cmd == "outputs":
        from .doctor import cmd_outputs; cmd_outputs(args)
    elif args.cmd == "wm":
        from . import wm
        getattr(wm, f"cmd_{args.wmcmd}")(args)


if __name__ == "__main__":
    main()
