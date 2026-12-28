from pathlib import Path
import json
import re
import sqlite3
import unittest


ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "docs/design"


class DesignDocumentTests(unittest.TestCase):
    def read(self, path):
        return path.read_text(encoding="utf-8")

    def test_required_design_artifacts_exist(self):
        for name in (
            "overview-design.md", "database-design.md", "openapi.yaml", "review-record.md",
            "detailed-design.md", "test-plan.md", "review-record-07.md",
        ):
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

        detailed = self.read(DESIGN / "detailed-design.md")
        for token in (
            "CoChangeQueryPort", "RiskAnalysisJob", "history", "analysis",
            "RepositoryAccessPort", "PullRequestSyncService", "GitHubPullRequestSourcePort",
            "snapshot_created_at",
        ):
            self.assertIn(token, detailed)
        openapi = self.read(DESIGN / "openapi.yaml")
        self.assertIn("snapshot_created_at", openapi)
        iteration = self.read(ROOT / "docs/project/iteration-plan.md")
        for token in ("M1", "M2", "2026-12-31", "2027-01-07", "US09", "合计两周"):
            self.assertIn(token, iteration)
        test_plan = self.read(DESIGN / "test-plan.md")
        for token in (
            "UT-HIST-01", "IT-ANALYSIS-01", "E2E-M1-01", "PT-NFR01-01",
            "覆盖率", "客户视角",
        ):
            self.assertIn(token, test_plan)
        for model in (
            "models/component/component-diagram.mmd",
            "models/deployment/deployment-diagram.mmd",
        ):
            self.assertTrue((ROOT / model).is_file(), model)
        review_07 = self.read(DESIGN / "review-record-07.md")
        self.assertIn("待真实评审", review_07)
        milestones = json.loads(self.read(ROOT / ".github/milestones.json"))
        self.assertEqual(
            [item["title"] for item in milestones["milestones"]],
            ["M1 垂直切片：固定报告与历史关联", "M2 真实接入与可信报告"],
        )
        self.assertTrue(all(item["issues"] for item in milestones["milestones"]))

    def test_overview_covers_architecture_database_api_and_requirements(self):
        overview = self.read(DESIGN / "overview-design.md")
        for token in (
            "模块化单体", "flowchart LR", "PostgreSQL", "database-design.md", "openapi.yaml",
            "review-record.md", "deployment-diagram.mmd", "部署图",
        ):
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
        self.assertEqual(len(tables), 30)
        self.assertEqual(len(tables), len(set(tables)))
        for table in (
            "app_user", "project_membership", "repository", "history_snapshot", "cochange_relation",
            "risk_rule_set", "rule_version", "scoring_policy", "analysis_request", "risk_analysis_job", "risk_assessment", "file_check",
            "evaluation_report",
        ):
            self.assertIn(table, database)

    def test_analysis_index_preserves_aborted_jobs_and_prevents_duplicate_work(self):
        # Exercise the portable partial index only. PostgreSQL migration is tested separately.
        database = self.read(DESIGN / "database-design.md")
        index = re.search(r"CREATE UNIQUE INDEX uq_analysis_non_aborted[^;]+;", database)
        self.assertIsNotNone(index)
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE risk_analysis_job (pr_version_id, snapshot_id, rule_version_id, status)")
        insert = "INSERT INTO risk_analysis_job VALUES (1, 2, 3, ?)"
        db.execute(index.group())
        db.execute(insert, ("ABORTED",))
        db.execute(insert, ("ABORTED",))
        for state in ("PENDING", "RUNNING", "FAILED", "SUCCEEDED"):
            with self.subTest(state=state):
                db.execute(insert, (state,))
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(insert, ("PENDING",))
                db.execute("DELETE FROM risk_analysis_job WHERE status = ?", (state,))

    def test_lesson_07_review_cases_are_defined_in_the_plan(self):
        review = self.read(DESIGN / "review-record-07.md")
        changes = review.split("### 4.3 ", 1)[1].split("## 5.", 1)[0]
        rows = [line for line in changes.splitlines() if line.startswith(("| A 第", "| B-07-"))]
        self.assertEqual(len(rows), 7)
        plan = self.read(DESIGN / "test-plan.md").split("## 8.", 1)[0]
        defined = set(re.findall(r"^\| `([A-Z0-9-]+)`", plan, re.M))
        for row in rows:
            with self.subTest(item=row.split("|")[1]):
                cases = re.findall(r"[A-Z]+-[A-Z0-9]+-\d{2}", row.split("|")[-2])
                self.assertTrue(cases)
                self.assertFalse(set(cases) - defined)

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
