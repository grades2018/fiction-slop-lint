#!/usr/bin/env python3
"""Export fiction-slop-lint's pattern rules as a Vale style (FictionSlopLint).

Vale uses Go (RE2) regular expressions. Python-only syntax (lookahead,
lookbehind, backreferences) cannot be expressed, so a pattern that uses it is
left out, and a rule is exported with whatever patterns remain. Density rules
(repeat counts per 1000 words), metric rules and rules with an exclusion
pattern have no direct Vale equivalent and are not exported. Everything that
is left out is listed in manifest.json, so nothing is hidden.

Usage: python3 tools/export_vale.py [OUT_DIR]   (default: vale/FictionSlopLint)
       python3 tools/export_vale.py --zip FILE     (build the release asset FictionSlopLint.zip)
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "fiction_slop_lint" / "data" / "rules.json"
LINK = "https://github.com/grades2018/fiction-slop-lint/blob/main/docs/RULES.md"
LEVELS = {"error": "error", "warn": "warning", "info": "suggestion"}
# Python-only constructs that Go's RE2 rejects.
UNSUPPORTED = re.compile(r"\(\?[=!]|\(\?<[=!]|\\[1-9]|\(\?>|[*+?]\+")


def yaml_str(text):
    return json.dumps(text, ensure_ascii=False)


def export(out_dir):
    data = json.loads(RULES.read_text(encoding="utf-8"))
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    manifest = {"source_rules": len(data["rules"]), "exported": [], "partial": [], "skipped": []}
    for rule in data["rules"]:
        rid = rule["id"]
        if rule["type"] != "pattern":
            manifest["skipped"].append({"id": rid, "reason": rule["type"] + " rule has no Vale equivalent"})
            continue
        if rule.get("exclude"):
            manifest["skipped"].append({"id": rid, "reason": "uses an exclusion pattern"})
            continue
        keep = [p for p in rule["patterns"] if not UNSUPPORTED.search(p)]
        if not keep:
            manifest["skipped"].append({"id": rid, "reason": "every pattern needs lookaround or backreferences"})
            continue
        message = rule["message"].replace("%", "%%") + " (%s)"
        if rule.get("suggestion"):
            message = rule["message"].replace("%", "%%") + " Matched: %s. " + rule["suggestion"].replace("%", "%%")
        lines = [
            "extends: existence",
            "message: " + yaml_str(message),
            "link: " + LINK,
            "level: " + LEVELS[rule["severity"]],
            "ignorecase: " + ("false" if rule.get("case_sensitive") else "true"),
            "nonword: true",
            "tokens:",
        ]
        lines += ["  - " + yaml_str(p) for p in keep]
        (out_dir / (rid + ".yml")).write_text("\n".join(lines) + "\n", encoding="utf-8")
        entry = {"id": rid, "category": rule["category"], "patterns": len(keep), "of": len(rule["patterns"])}
        (manifest["exported"] if len(keep) == len(rule["patterns"]) else manifest["partial"]).append(entry)
    (out_dir / "meta.json").write_text(json.dumps({
        "feed": "https://github.com/grades2018/fiction-slop-lint/releases.atom",
        "vale_version": ">=3.0.0",
        "license_files": ["LICENSE"],
    }, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(ROOT / "LICENSE", out_dir / "LICENSE")
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_zip(zip_path):
    """Zip vale/FictionSlopLint as one FictionSlopLint/ directory (what Vale expects)."""
    src = ROOT / "vale" / "FictionSlopLint"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.iterdir()):
            z.write(f, "FictionSlopLint/" + f.name)
    return zip_path


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--zip":
        print("wrote", build_zip(sys.argv[2]))
        sys.exit(0)
    target = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "vale" / "FictionSlopLint")
    m = export(target)
    print("exported %d, partial %d, skipped %d of %d rules" % (
        len(m["exported"]), len(m["partial"]), len(m["skipped"]), m["source_rules"]))
