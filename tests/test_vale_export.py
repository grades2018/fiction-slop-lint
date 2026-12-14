import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import export_vale  # noqa: E402


class ValeExportTests(unittest.TestCase):
    def test_export_layout_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "FictionSlopLint"
            m = export_vale.export(out)
            total = len(m["exported"]) + len(m["partial"]) + len(m["skipped"])
            self.assertEqual(total, m["source_rules"])
            self.assertTrue((out / "meta.json").exists())
            self.assertTrue((out / "LICENSE").exists())
            self.assertEqual(len(list(out.glob("*.yml"))), len(m["exported"]) + len(m["partial"]))
            meta = json.loads((out / "meta.json").read_text())
            self.assertEqual(meta["license_files"], ["LICENSE"])

    def test_no_python_only_regex_left(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "FictionSlopLint"
            export_vale.export(out)
            for f in out.glob("*.yml"):
                for line in f.read_text().splitlines():
                    if line.startswith("  - "):
                        self.assertIsNone(export_vale.UNSUPPORTED.search(line), f.name)

    def test_committed_style_is_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "FictionSlopLint"
            export_vale.export(out)
            committed = ROOT / "vale" / "FictionSlopLint"
            for f in sorted(out.iterdir()):
                self.assertEqual(f.read_text(), (committed / f.name).read_text(), f.name)

    @unittest.skipUnless(shutil.which("vale"), "vale is not installed")
    def test_vale_flags_examples(self):
        data = json.loads((ROOT / "fiction_slop_lint" / "data" / "rules.json").read_text())
        man = json.loads((ROOT / "vale" / "FictionSlopLint" / "manifest.json").read_text())
        ids = {e["id"] for e in man["exported"] + man["partial"]}
        pairs = [(r["id"], e.strip()) for r in data["rules"] if r["id"] in ids for e in r.get("examples", [])]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copytree(ROOT / "vale" / "FictionSlopLint", tmp / "styles" / "FictionSlopLint")
            (tmp / ".vale.ini").write_text("StylesPath = styles\nMinAlertLevel = suggestion\n[*.md]\nBasedOnStyles = FictionSlopLint\n")
            (tmp / "ex.md").write_text("\n\n".join(e for _, e in pairs) + "\n")
            res = subprocess.run(["vale", "--output=JSON", "ex.md"], cwd=tmp, capture_output=True, text=True)
            alerts = json.loads(res.stdout).get("ex.md", [])
        fired = {}
        for a in alerts:
            fired.setdefault(a["Line"], set()).add(a["Check"].split(".", 1)[1])
        hit = sum(1 for n, (rid, _) in enumerate(pairs) if rid in fired.get(2 * n + 1, set()))
        self.assertGreaterEqual(hit / len(pairs), 0.9)


if __name__ == "__main__":
    unittest.main()
