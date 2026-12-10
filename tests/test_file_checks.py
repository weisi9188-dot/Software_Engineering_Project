import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from prototype.paths import Target, verified_targets
from prototype.evaluate import file_kind, summarize
from prototype.recommend import display, recommend
from prototype.review import main
from prototype.review_store import analyze, connect, file_checks, load_report, record_check, sync


class FileReviewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), "-c", "user.name=Fixture",
            "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args]).strip().decode()

    def commit(self, files):
        for name, value in files.items():
            (self.root / name).write_text(value, encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def report(self):
        for n in "12":
            self.commit({"entry.py": "entry"+n, "old.py": "logic"+n, "drop.py": "drop"+n,
                         "other.py": "other"+n})
        self.git("mv", "old.py", "中间 名.py")
        rename1 = self.commit({})
        self.git("mv", "中间 名.py", "final.py")
        (self.root / "drop.py").unlink()
        base = self.commit({})
        head = self.commit({"entry.py": "feature"})
        snap, _ = sync(self.db, self.root, base)
        report = analyze(self.db, self.root, 9, head, snap)
        return report, (rename1, base)

    def test_verified_targets_and_two_file_checks(self):
        r, shas = self.report()
        items = {x["target"]: x for x in r["analysis"]["candidates"]}
        self.assertEqual(set(items), {"final.py", "other.py"})
        source = items["final.py"]["sources"][0]
        self.assertEqual(source["target"], "old.py")
        self.assertEqual(source["support"], 2)
        self.assertEqual(tuple(source["rename_commits"]), shas)
        self.assertEqual(len(set(source["commits"])), 2)
        first = record_check(self.db, r["id"], "final.py", "demo", "needs-tests", "补边界用例")
        self.assertEqual(first, record_check(self.db, r["id"], "final.py", "demo", "needs-tests", "补边界用例"))
        record_check(self.db, r["id"], "other.py", "demo", "no-impact")
        self.assertEqual(len(file_checks(self.db, r["id"])), 2)
        record_check(self.db, r["id"], "final.py", "demo", "no-impact", "已补测")
        record_check(self.db, r["id"], "final.py", "peer", "uncertain")
        self.assertEqual(len(file_checks(self.db, r["id"])), 3)
        self.assertEqual(len(file_checks(self.db, r["id"], history=True)), 4)
        self.assertEqual(load_report(self.db, r["id"]), r)
        for args in [("old.py","demo","no-impact"), ("final.py"," ","needs-tests"),
                     ("other.py","demo","bad")]:
            with self.assertRaises(ValueError):
                record_check(self.db, r["id"], *args)
        self.assertEqual(file_checks(self.db, r["id"], history=True)[0], first)
        head2 = self.commit({"entry.py": "feature2"})
        r2 = analyze(self.db, self.root, 9, head2, r["snapshot_id"])
        self.assertEqual(file_checks(self.db, r2["id"]), [])

    def test_untracked_worktree_and_ambiguous_identical_files(self):
        self.commit({"a":"same", "b":"same"})
        self.git("mv","a","c")
        self.git("mv","b","d")
        head = self.commit({})
        (self.root/"a").write_text("only in working tree")
        (self.root/"c").unlink()
        self.assertEqual(verified_targets(self.root, head, {"a","b","c"}), {"c": Target("c")})

    def test_filter_before_top_and_changed_target_exclusion(self):
        rows = [dict(source="input", target=t, support=s, source_change_count=8, commits=[])
                for t,s in [("gone",8),("old",7),("alive",3)]]
        idx = {"relations": rows, "file_counts":{"input":8}}
        result = recommend(idx, ["input","new"], top=1, verified={"old":Target("new"),"alive":Target("alive")})
        self.assertEqual([i["target"] for i in result["candidates"]], ["alive"])

    def test_small_sample_message_and_experimental_ranking(self):
        rows = [dict(source=s, target=t, support=k, source_change_count=n, commits=[])
                for s,t,k,n in [("A","small",2,2),("B","large",18,25)]]
        idx = {"relations": rows,"file_counts":{"A":2,"B":25}}
        a = recommend(idx, ["A","B"])
        b = recommend(idx, ["A","B"], ranking="wilson")
        self.assertEqual([r["target"] for r in a["candidates"]], ["small","large"])
        self.assertEqual([r["target"] for r in b["candidates"]], ["large","small"])
        with redirect_stdout(io.StringIO()) as out:
            display(a)
        self.assertIn("仅有 2 次", out.getvalue())
        self.assertIn("2/2", out.getvalue())

    def test_check_cli_persists_history_and_does_not_rewrite_report(self):
        r, _ = self.report()
        name = str(self.root/"reviews.sqlite")
        import sqlite3
        with sqlite3.connect(name) as disk:
            self.db.backup(disk)
        disk.close()
        def cli(*args):
            with patch("sys.argv", ["review","--db",name,*args]), redirect_stdout(io.StringIO()) as capture:
                main()
            return json.loads(capture.getvalue())
        for verdict in ("needs-tests","no-impact"):
            cli("check","--id",r["id"],"--file","final.py","--reviewer","demo","--verdict",verdict)
        latest = cli("show","--id",r["id"],"--json")
        history = cli("show","--id",r["id"],"--json","--history")
        self.assertEqual([c["verdict"] for c in latest["file_checks"]], ["no-impact"])
        self.assertEqual([c["verdict"] for c in history["file_checks"]], ["needs-tests","no-impact"])
        self.assertEqual((latest["head_sha"], latest["analysis"]), (r["head_sha"], r["analysis"]))

    def test_legacy_reports_are_readable_and_cannot_receive_unverified_checks(self):
        legacy = {"id":"legacy","analysis":{"candidates":[{"target":"legacy.py"}]}}
        with self.db:
            self.db.execute("INSERT INTO reports VALUES(?,?,?)", ("legacy","repo",json.dumps(legacy)))
        self.assertEqual(load_report(self.db, "legacy"), legacy)
        with self.assertRaisesRegex(ValueError, "重新分析"):
            record_check(self.db, "legacy","legacy.py","demo","no-impact")


class EvaluationTests(unittest.TestCase):
    def test_classification_and_denominators(self):
        self.assertEqual([file_kind(p) for p in ["src/api.py","tests/api.py","docs/conf.py","tox.ini"]],
                         ["source","tests","docs","other"])
        rows = [dict(hidden="a", cochange=[], wilson=["a"], hot_files=["b"])]
        self.assertEqual(summarize(rows), {"samples":1,"cochange":0,"wilson":1,"hot_files":0})

    def test_published_comparisons_match_trials_and_preserve_click_split(self):
        directory = Path(__file__).resolve().parents[1]/"docs"/"experiments"
        for file in directory.glob("*-rank-comparison.json"):
            result = json.loads(file.read_text(encoding="utf-8"))
            trial = result["trials"]
            self.assertEqual(summarize(trial), {"samples":result["eligible"],"cochange":result["cochange_hits"],
                             "wilson":result["wilson_hits"],"hot_files":result["hot_file_hits"]})
            for k, metrics in result["by_kind"].items():
                self.assertEqual(summarize([t for t in trial if t["kind"] == k]), metrics)
            if file.name.startswith("click-"):
                old = json.loads((directory/"click-8.1.7-results.json").read_text(encoding="utf-8"))
                self.assertEqual([{k:t[k] for k in ("sha","hidden","hot_files","cochange")} for t in trial],
                                 old["trials"])
