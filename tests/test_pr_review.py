from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from prototype.cochange import calculate_cochanges
from prototype.evaluate import evaluate
from prototype.history import collect_git_history
from prototype.recommend import evidence_ref, recommend
from prototype.review_store import analyze, connect, freshness, load_report, sync


class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.index = calculate_cochanges([
            {"sha": s, "files": files} for s, files in [
                ("1", ["A", "B", "X", "Y"]), ("2", ["A", "B", "X", "Y"]),
                ("3", ["A", "Z"]), ("4", ["A", "Z"])]], min_support=2)

    def test_excludes_changed_deduplicates_candidates_preserves_all_evidence(self):
        report = recommend(self.index, ["A", "B", "A", "new"])
        self.assertEqual(report["low_history"], ["new"])
        candidates = report["candidates"]
        self.assertEqual([c["target"] for c in candidates], ["X", "Y", "Z"])
        sources = candidates[0]["sources"]
        self.assertEqual([(s["source"], s["score"]) for s in sources], [("B", 1), ("A", .5)])
        self.assertEqual(sources[0]["commits"], ["1", "2"])
        self.assertEqual(recommend(self.index, ["A", "B"], top=1)["candidates"], candidates[:1])

    def test_threshold_applied_to_each_explanation(self):
        report = recommend(self.index, ["A", "B"], min_score=.75)
        self.assertEqual([c["target"] for c in report["candidates"]], ["X", "Y"])
        self.assertEqual([s["source"] for s in report["candidates"][0]["sources"]], ["B"])

    def test_empty_states_and_parameters(self):
        self.assertEqual(recommend(self.index, [])["status"], "no_changes")
        self.assertEqual(recommend(self.index, ["new"])["status"], "insufficient_history")
        self.assertEqual(recommend(self.index, list("ABXYZ"))["status"], "no_match")
        for kw in ({"min_score": 1.1}, {"top": 0}, {"min_support": 0}):
            with self.assertRaises(ValueError):
                recommend(self.index, ["A"], **kw)

    def test_commit_links_only_for_full_shas(self):
        self.assertEqual(evidence_ref("demo-01", "group/repo"), "demo-01")
        self.assertEqual(evidence_ref("a"*40, "g/r"), "https://github.com/g/r/commit/" + "a"*40)

    def test_sample_cli(self):
        cmd = [sys.executable, "-m", "prototype.cochange", "--input",
               str(Path(__file__).resolve().parents[1] / "examples/sample_git_history.json"),
               "--pr-files", "src/auth.py", "src/permissions.py"]
        import os
        text = subprocess.check_output(cmd, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING":"utf-8"})
        self.assertIn("建议检查 src/api.py", text)
        self.assertIn("共同修改 2/6 次", text)
        self.assertNotIn("建议检查 src/permissions.py", text)


class ReportStoreTests(unittest.TestCase):
    def test_incremental_sync_snapshots_and_base_only_change(self):
        with TemporaryDirectory() as td, closing(connect(":memory:")) as db:
            root = Path(td)
            def git(*args):
                return subprocess.check_output(["git", "-C", td, "-c", "user.name=Unit",
                    "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args]).strip().decode()
            def commit(names, n):
                for name in names:
                    (root / name).write_text(str(n), encoding="utf-8")
                git("add", "--all")
                git("commit", "-qm", str(n))
                return git("rev-parse", "HEAD")
            git("init", "-q")
            commit(["A","B"], 1)
            b1 = commit(["A","B"], 2)
            git("branch", "target", b1)
            git("switch", "-qc", "topic")
            head = commit(["A"], 3)
            s1, added = sync(db, td, b1)
            self.assertEqual(added, 2)
            self.assertEqual(sync(db, td, b1), (s1, 0))
            first = analyze(db, td, 8, head, s1)
            self.assertEqual(first["analysis"]["candidates"][0]["target"], "B")
            self.assertEqual(first, analyze(db, td, 8, head, s1))
            self.assertEqual(freshness(db, first["id"], td, b1, head), [])
            git("switch", "-q", "target")
            b2 = commit(["X"], 4)
            self.assertEqual(freshness(db, first["id"], td, b2, head), ["base_sha"])
            s2, added = sync(db, td, b2)
            self.assertEqual(added, 1)
            second = analyze(db, td, 8, head, s2)
            self.assertNotEqual(second["id"], first["id"])
            self.assertEqual(second["analysis"]["changed_files"], ["A"])
            self.assertEqual(freshness(db, first["id"], td, b1, b2), ["head_sha"])
            self.assertEqual(load_report(db, first["id"]), first)
            index = json.loads(db.execute("SELECT payload FROM snapshots WHERE id=?", (s2,)).fetchone()[0])
            self.assertEqual(index, calculate_cochanges(collect_git_history(td, ref=b2)))
            for snapshot, tip in [(s2,"missing-ref"), ("missing-id",head)]:
                with self.assertRaises((ValueError,subprocess.CalledProcessError)):
                    analyze(db, td, 8, tip, snapshot)
            self.assertEqual(db.execute("SELECT count(*) FROM reports").fetchone()[0], 2)
            study = evaluate(td, b1, train_limit=1, test_span=1)
            self.assertEqual(study["eligible"], 1)
            self.assertNotEqual(study["train_cutoff"], study["trials"][0]["sha"])
            self.assertEqual(study["cochange_hits"], 0)  # 训练期只有一次共同修改。
            self.assertEqual(study["hot_file_hits"], 1)
