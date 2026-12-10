from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from prototype.cochange import calculate_cochanges, related_to
from prototype.history import collect_git_history, changed_files


class HistoryTests(unittest.TestCase):
    def test_replayed_batch_is_idempotent_and_cannot_create_evidence(self):
        batch = [{"sha": "one", "files": ["A", "B"]},
                 {"sha": "large", "files": ["A", "B", "C"]}]
        first = calculate_cochanges(batch, max_files_per_commit=2)
        replay = calculate_cochanges(batch * 2, max_files_per_commit=2)
        self.assertEqual(first, replay)
        self.assertEqual(replay["relations"], [])

    def test_duplicate_paths_in_different_order_are_equivalent(self):
        charges = [{"sha": "one", "files": ["A", "B"]},
                   {"sha": "one", "files": ["B", "A", "A"]}]
        result = calculate_cochanges(charges, min_support=1)
        self.assertEqual(related_to(result, "A")[0]["commits"], ["one"])

    def test_missing_id_and_conflicting_replay_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_cochanges([{"files": ["A"]}])
        with self.assertRaises(ValueError):
            calculate_cochanges([{"sha": "x", "files": ["A"]},
                                 {"sha": "x", "files": ["B"]}])

    def test_real_git_paths_and_fixed_revision(self):
        with TemporaryDirectory() as td:
            root = Path(td)

            def git(*args):
                return subprocess.check_output(["git", "-C", td, "-c", "user.name=Unit",
                                                "-c", "user.email=test@example.invalid",
                                                "-c", "commit.gpgsign=false", *args]).strip()

            git("init", "-q")
            name = "中文 路径.txt"
            companion = "__CHANGE_SCOPE_COMMIT__ordinary-file"
            for i in range(2):
                for path in (name, companion):
                    (root / path).write_text(str(i), encoding="utf-8")
                git("add", "--all")
                git("commit", "-qm", str(i))
            base = git("rev-parse", "HEAD").decode()
            git("commit", "--allow-empty", "-qm", "empty")
            (root / "本次 PR.txt").write_text("x", encoding="utf-8")
            git("add", "--all")
            git("commit", "-qm", "new")
            self.assertEqual(changed_files(td, base, "HEAD"), ["本次 PR.txt"])
            history = collect_git_history(td, ref=base)
            self.assertEqual(len(history), 2)
            for commit in history:
                self.assertEqual(set(commit["files"]), {name, companion})
                self.assertGreater(commit["time"], 0)
            self.assertEqual(related_to(calculate_cochanges(history), name)[0]["support"], 2)
            all_changes = collect_git_history(td)
            self.assertEqual(len(all_changes), 3)  # Git 的 ACMR 过滤不返回空提交。
            self.assertEqual(all_changes[0]["files"], ["本次 PR.txt"])
