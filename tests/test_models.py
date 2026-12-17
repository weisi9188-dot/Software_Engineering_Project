from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    "class/class-diagram.mmd", "state/analysis-job.mmd", "state/risk-assessment.mmd",
    "sequence/UC06-risk-analysis.mmd", "sequence/UC09-cochange-query.mmd",
    "sequence/UC19-rule-config.mmd",
)
ACTIVITY_SOURCES = ("activity/UC06.mmd", "activity/UC09.mmd", "activity/UC19.mmd")


class ModelTests(unittest.TestCase):
    def test_embedded_diagrams_match_sources(self):
        body = (ROOT / "docs/analysis-modeling.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```mermaid\n(.*?)\n```", body, re.S)
        self.assertEqual(len(blocks), len(SOURCES))
        for src, block in zip(SOURCES, blocks):
            with self.subTest(src=src):
                lines = (ROOT / "models" / src).read_text(encoding="utf-8").splitlines()
                canonical = "\n".join(s for s in lines if not s.lstrip().startswith("%%")).strip()
                self.assertEqual(block.strip(), canonical)

    def test_report_snapshot_fields_and_cardinality(self):
        source = (ROOT / "models" / SOURCES[0]).read_text(encoding="utf-8")
        self.assertIn('AnalysisJob "1" --> "0..1" RiskAssessment', source)
        for name in ("AnalysisJob", "RiskAssessment"):
            fields = re.search(r"class " + name + r" \{([^}]+)\}", source).group(1)
            for key in ("headSha", "baseSha", "snapshotId", "ruleVersionId"):
                self.assertIn(key, fields)

    def test_embedded_activity_diagrams_match_sources(self):
        body = (ROOT / "docs/requirements/detailed-use-cases.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```mermaid\n(.*?)\n```", body, re.S)
        self.assertEqual(len(blocks), len(ACTIVITY_SOURCES))
        for src, block in zip(ACTIVITY_SOURCES, blocks):
            with self.subTest(src=src):
                lines = (ROOT / "models" / src).read_text(encoding="utf-8").splitlines()
                canonical = "\n".join(s for s in lines if not s.lstrip().startswith("%%")).strip()
                self.assertEqual(block.strip(), canonical)
