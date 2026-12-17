from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "docs/design"


class DesignDocumentTests(unittest.TestCase):
    def read(self, path):
        return path.read_text(encoding="utf-8")

    def test_required_design_artifacts_exist(self):
        for name in ("overview-design.md", "database-design.md", "openapi.yaml", "review-record.md"):
            self.assertTrue((DESIGN / name).is_file(), name)
        all_adr_markdown = sorted((ROOT / "docs/adr").glob("*.md"))
        adrs = sorted((ROOT / "docs/adr").glob("ADR-*.md"))
        self.assertGreaterEqual(len(adrs), 1)
        self.assertEqual(all_adr_markdown, adrs)
        overview = self.read(DESIGN / "overview-design.md")
        for adr in adrs:
            self.assertIn(adr.name, overview)
            body = self.read(adr)
            for heading in ("选了什么：", "为什么：", "放弃了什么："):
                self.assertIn(heading, body, f"{adr.name} missing {heading}")

    def test_overview_covers_architecture_database_api_and_requirements(self):
        overview = self.read(DESIGN / "overview-design.md")
        for token in ("模块化单体", "flowchart LR", "PostgreSQL", "database-design.md", "openapi.yaml", "review-record.md"):
            self.assertIn(token, overview)
        for number in range(1, 23):
            self.assertIn(f"FR-{number:02d}", overview)
        for number in range(1, 4):
            self.assertIn(f"NFR-{number:02d}", overview)

        database = self.read(DESIGN / "database-design.md")
        for token in ("erDiagram", "三范式", "1NF", "2NF", "3NF", "v_risk_assessment_result"):
            self.assertIn(token, database)
        dictionary = database.split("## 3. 表字典与约束", 1)[1].split("## 4.", 1)[0]
        tables = re.findall(r"^\| .([a-z_]+). \|", dictionary, re.M)
        self.assertEqual(len(tables), 28)
        self.assertEqual(len(tables), len(set(tables)))
        for table in (
            "app_user", "project_membership", "repository", "history_snapshot", "cochange_relation",
            "risk_rule_set", "rule_version", "risk_analysis_job", "risk_assessment", "file_check",
            "evaluation_report",
        ):
            self.assertIn(table, database)

    def test_openapi_contract_has_unique_operations_and_resolved_schema_refs(self):
        text = self.read(DESIGN / "openapi.yaml")
        self.assertTrue(text.startswith("openapi: 3.1.0\n"))
        self.assertNotIn("\t", text)
        methods = re.findall(r"^    (get|post|put|patch|delete):$", text, re.M)
        operation_ids = re.findall(r"^      operationId: ([A-Za-z0-9_]+)$", text, re.M)
        self.assertGreaterEqual(len(methods), 30)
        self.assertEqual(len(operation_ids), len(methods))
        self.assertEqual(len(operation_ids), len(set(operation_ids)))

        schemas = text.split("\n  schemas:\n", 1)[1]
        defined = set(re.findall(r"^    ([A-Za-z0-9_]+):$", schemas, re.M))
        referenced = set(re.findall(r"#/components/schemas/([A-Za-z0-9_]+)", text))
        self.assertFalse(referenced - defined, f"Undefined schemas: {sorted(referenced - defined)}")
        for token in ("Cookie", "Idempotency-Key", "401", "403", "422", "analysis-jobs", "related-files", "rule-comparisons"):
            self.assertIn(token, text)

    def test_review_record_keeps_human_signoff_pending(self):
        record = self.read(DESIGN / "review-record.md")
        self.assertIn("待组内成员与教师真实评审", record)
        self.assertIn("待填写", record)
        for item in ("CHK-D01", "CHK-D06", "CHK-D07", "CHK-D11"):
            self.assertIn(item, record)
