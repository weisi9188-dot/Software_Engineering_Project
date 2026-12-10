"""课堂用的虚构 PR。在临时 Git 仓库内跑通改名、推荐、核查和回读。"""
from contextlib import closing
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from prototype.recommend import display
from prototype.review_store import VERDICTS, analyze, connect, file_checks, record_check, sync


def main():
    with TemporaryDirectory() as td, closing(connect(":memory:")) as db:
        folder = Path(td)

        def git(*args):
            return subprocess.check_output(["git", "-C", td, "-c", "user.name=CourseDemo",
                "-c", "user.email=demo@example.invalid", "-c", "commit.gpgsign=false", *args]).decode().strip()

        def commit(message):
            git("add", "--all")
            git("commit", "-qm", message)
            return git("rev-parse", "HEAD")

        git("init", "-q")
        for i in (1, 2):
            for name in ("entry.py", "old_api.py", "config.py"):
                (folder/name).write_text(f"# {name} demo {i}\n", encoding="utf-8")
            commit(f"history {i}")
        git("mv", "old_api.py", "api.py")
        base = commit("rename API")
        (folder/"entry.py").write_text("# feature\n", encoding="utf-8")
        head = commit("change entry")
        snapshot, _ = sync(db, td, base)
        report = analyze(db, td, 1, head, snapshot)
        print("虚构课堂样例 · PR #1 · 只修改 entry.py")
        display(report["analysis"])
        record_check(db, report["id"], "api.py", "demo-reviewer", "needs-tests", "补入口参数边界测试")
        record_check(db, report["id"], "config.py", "demo-reviewer", "no-impact", "已核对配置字段")
        print("\n同一份报告的两项核查结果")
        for row in file_checks(db, report["id"]):
            print(f"{row['path']} · {VERDICTS[row['verdict']]} · {row['reviewer']} · {row['created']}")


if __name__ == "__main__":
    main()
