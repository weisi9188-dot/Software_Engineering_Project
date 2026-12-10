"""python -m prototype.review --db PATH sync|analyze|show --help"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess

from .recommend import display
from .review_store import analyze, connect, freshness, load_report, sync


def main():
    parser = argparse.ArgumentParser(description="在本地同步 Git、分析 PR 文件并读取已保存的报告")
    parser.add_argument("--db", required=True, help="本地 SQLite 文件")
    subs = parser.add_subparsers(dest="cmd", required=True)
    s = subs.add_parser("sync")
    s.add_argument("--repo", required=True)
    s.add_argument("--base", required=True)
    s.add_argument("--limit", type=int, default=300)
    s.add_argument("--min-support", type=int, default=2)
    s.add_argument("--max-files", type=int, default=30)
    a = subs.add_parser("analyze")
    a.add_argument("--repo", required=True)
    a.add_argument("--pr", type=int, required=True)
    a.add_argument("--head", required=True)
    a.add_argument("--snapshot", required=True)
    a.add_argument("--top", type=int, default=5)
    a.add_argument("--min-score", type=float, default=0)
    view = subs.add_parser("show")
    view.add_argument("--id", required=True)
    view.add_argument("--repo")
    view.add_argument("--base")
    view.add_argument("--head")
    view.add_argument("--github-repo")
    view.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.cmd == "show" and any((args.repo, args.base, args.head)) and not all((args.repo, args.base, args.head)):
        parser.error("核对版本需要同时提供 --repo、--base 和 --head")
    if args.cmd != "sync" and not Path(args.db).is_file():
        parser.error("数据库不存在，请先同步")
    try:
        with closing(connect(args.db)) as db:
            if args.cmd == "sync":
                sid, count = sync(db, args.repo, args.base, limit=args.limit,
                                  max_files=args.max_files, min_support=args.min_support)
                print(json.dumps({"snapshot_id": sid, "new_commits": count}))
            elif args.cmd == "analyze":
                result = analyze(db, args.repo, args.pr, args.head, args.snapshot,
                                 top=args.top, min_score=args.min_score)
                print(json.dumps({"report_id": result["id"]}))
            else:
                report = load_report(db, args.id)
                changed = freshness(db, args.id, args.repo, args.base, args.head) if args.repo else None
                state = "未核对当前版本" if changed is None else (
                    "已过期：" + ", ".join(changed) if changed else "与指定版本一致")
                if args.json:
                    print(json.dumps({**report, "version_status": state}, ensure_ascii=True))
                else:
                    print(f"PR #{report['pr']} · 文件核查报告 · {state}")
                    print(f"生成时间 {report['created']}，索引时间 {report['snapshot_time']}")
                    display(report["analysis"], args.github_repo)
    except (ValueError, sqlite3.Error, OSError, subprocess.CalledProcessError) as e:
        parser.exit(1, f"操作失败：{e}\n")


if __name__ == "__main__":
    main()
