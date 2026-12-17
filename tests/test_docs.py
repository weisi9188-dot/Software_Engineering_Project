from collections import Counter
from pathlib import Path
import re
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_relative_markdown_links_resolve(self):
        link = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
        missing = []
        markdown = [path for path in ROOT.rglob("*.md") if ".git" not in path.parts]
        for path in markdown:
            for target in link.findall(path.read_text(encoding="utf-8")):
                target = target.strip().split()[0].strip("<>")
                if target.startswith(("http:", "https:", "mailto:", "#")):
                    continue
                relative = unquote(target.split("#", 1)[0])
                if relative and not (path.parent / relative).exists():
                    missing.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [])

    def test_requirements_trace_and_stories_are_complete(self):
        srs = self.read("docs/requirements/SRS_v1.0.md")
        expected_requirements = [f"FR-{n:02d}" for n in range(1, 23)]
        expected_requirements += [f"NFR-{n:02d}" for n in range(1, 4)]
        self.assertEqual(re.findall(r"^\| (FR-\d{2}) \|", srs, re.M), expected_requirements[:22])
        self.assertEqual(re.findall(r"^\| (NFR-\d{2}) \|", srs, re.M), expected_requirements[22:])

        trace = self.read("docs/requirements/requirements-traceability.md")
        rows = [line for line in trace.splitlines() if re.match(r"^\| `(?:FR|NFR)-\d{2}` \|", line)]
        self.assertEqual(len(rows), 25)
        traced = [re.match(r"^\| `((?:FR|NFR)-\d{2})` \|", row).group(1) for row in rows]
        self.assertEqual(Counter(traced), Counter(expected_requirements))
        for row in rows:
            with self.subTest(row=row[:12]):
                self.assertIn("[类图][class]", row)
                self.assertRegex(row, r"TC-(?:UC|NFR)\d{2}-\d{2}")

        stories = self.read("docs/requirements/user-stories.md")
        headings = re.findall(r"^## US(\d{2}) .+$", stories, re.M)
        self.assertEqual(headings, [f"{n:02d}" for n in range(1, 26)])
        sections = re.split(r"(?=^## US\d{2} )", stories, flags=re.M)[1:]
        for n, section in enumerate(sections, 1):
            with self.subTest(story=n):
                for token in ("作为", "我想", "以便", "**Given**", "**When**", "**Then**"):
                    self.assertIn(token, section)
                self.assertIn(f"issues/{n})", section)
                self.assertRegex(section, r"当前负责人：\*\* @[A-Za-z0-9-]+")
                requirement = f"FR-{n:02d}" if n <= 22 else f"NFR-{n - 22:02d}"
                self.assertIn(f"映射：** {requirement} ·", section)

    def test_crc_cards_and_required_models(self):
        source = self.read("models/class/class-diagram.mmd")
        classes = re.findall(r"^\s*class (\w+) \{", source, re.M)
        self.assertGreaterEqual(len(classes), 15)
        self.assertEqual(len(classes), 18)

        modeling = self.read("docs/analysis-modeling.md")
        crc = modeling.split("### 1.1 分析类 CRC 卡", 1)[1].split("## 2. 状态图", 1)[0]
        documented = re.findall(r"^\| `([A-Za-z]+)` \|", crc, re.M)
        self.assertEqual(Counter(documented), Counter(classes))

        self.assertEqual(len(list((ROOT / "models/state").glob("*.mmd"))), 2)
        self.assertEqual(len(list((ROOT / "models/sequence").glob("*.mmd"))), 3)
        self.assertEqual(len(list((ROOT / "models/activity").glob("*.mmd"))), 3)
        detailed = self.read("docs/requirements/detailed-use-cases.md")
        self.assertEqual(len(re.findall(r"^## UC\d{2} ", detailed, re.M)), 3)
        use_cases = self.read("models/use-case-all.puml")
        self.assertEqual(len(re.findall(r"^\s*usecase \"UC\d{2}", use_cases, re.M)), 22)
