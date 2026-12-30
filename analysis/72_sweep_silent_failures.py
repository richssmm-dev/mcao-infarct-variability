#!/usr/bin/env python3
"""72_sweep_silent_failures.py  (phase 6 housekeeping)

Three silent failures surfaced during phase 6 - an empty secondary_proportions.csv that was reported as a
finished analysis, a spline model that never ran because of invalid formula syntax, and a figure skipped over
a wrong path. All three shared one shape: an error caught and then not reported, so the script finished with
exit code 0 and wrote a plausible-looking but wrong or absent result.

This sweep looks for the same shape everywhere else. It reports evidence, not verdicts: a flagged line is a
place to look, and several patterns below are legitimate in most uses (suppressWarnings on a deliberate
numeric coercion, for example). The empty-output check at the end is the only part that is direct evidence
rather than inference.

Run: python analysis/72_sweep_silent_failures.py
"""
import csv, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AN, OUT = ROOT / "analysis", ROOT / "data/processed/analysis"
findings = []

def add(sev, kind, f, line, text, why):
    findings.append(dict(severity=sev, kind=kind, file=f, line=line, code=text.strip()[:150], why=why))

# ---------- 1. empty or near-empty outputs: direct evidence --------------------
for p in sorted(OUT.glob("*.csv")):
    n = sum(1 for _ in open(p, encoding="utf-8", errors="replace"))
    if n == 0:
        add("high", "empty output", p.name, 0, "", "file is completely empty")
    elif n == 1:
        add("high", "header-only output", p.name, 0, "",
            "only a header row: the analysis produced no results but wrote a file anyway")

# ---------- 2. R: a caught error that is never reported ------------------------
for p in sorted(AN.glob("*.R")):
    src = open(p, encoding="utf-8", errors="replace").read().splitlines()
    for i, ln in enumerate(src, 1):
        if re.search(r'\btry\s*\(', ln) and "tryCatch" not in ln:
            window = " ".join(src[i-1:i+6])
            handled = re.search(r'try-error', window)
            reports = re.search(r'try-error[^#]{0,200}?(cat\(|warning\(|stop\(|message\(|say\()', window)
            if handled and not reports:
                add("medium", "error caught, not reported", p.name, i, ln,
                    "the try-error branch returns NULL/next without saying anything; the script then "
                    "continues and can write an empty or partial result")
            elif not handled:
                add("medium", "error never checked", p.name, i, ln,
                    "try() with no inherits(...,'try-error') check anywhere nearby: a failure flows on as "
                    "a try-error object")
        if re.search(r'tryCatch\(.*error\s*=\s*function\([^)]*\)\s*(NULL|NA|invisible\(NULL\))', ln):
            add("medium", "error swallowed", p.name, i, ln, "tryCatch returns NULL on error without reporting")

# ---------- 3. R: vocabulary assumptions in filters ----------------------------
# The Doppler bug: filtering free text against a fixed list silently drops every value spelled otherwise.
VOCAB = re.compile(r'(tolower\([^)]*\)|\b\w+)\s*%in%\s*c\(\s*"')
for p in sorted(AN.glob("*.R")):
    for i, ln in enumerate(open(p, encoding="utf-8", errors="replace").read().splitlines(), 1):
        if VOCAB.search(ln) and not re.search(r'_h\b|harmonis', ln):
            add("medium", "fixed vocabulary filter", p.name, i, ln,
                "matches free text against a fixed list; any value spelled differently is dropped without "
                "notice (this is exactly how S4 lost seven Doppler groups)")

# ---------- 4. R: writing a result without checking it has rows ----------------
for p in sorted(AN.glob("*.R")):
    src = open(p, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r'^.*write_csv\(([^,]+),', src, re.M):
        obj = m.group(1).strip()
        line = src[:m.start()].count("\n") + 1
        if not re.search(rf'nrow\(\s*{re.escape(obj)}\s*\)|if \(nrow', src):
            add("low", "result written unchecked", p.name, line, m.group(0),
                f"writes '{obj}' without ever checking nrow(): an empty result becomes a header-only file")

# ---------- 5. Python: swallowed exceptions ------------------------------------
for p in sorted(AN.glob("*.py")):
    if p.name == Path(__file__).name: continue
    src = open(p, encoding="utf-8", errors="replace").read().splitlines()
    for i, ln in enumerate(src, 1):
        if re.search(r'except\s*:', ln) or re.search(r'except\s+\w*(Exception|Error)[^:]*:\s*$', ln):
            nxt = src[i].strip() if i < len(src) else ""
            if nxt in ("pass", "continue") or nxt.startswith("return"):
                add("medium", "exception swallowed", p.name, i, ln + " / " + nxt,
                    "catches and discards the error; the loop moves on and the record is simply missing")

# ---------- report --------------------------------------------------------------
rank = {"high": 0, "medium": 1, "low": 2}
findings.sort(key=lambda f: (rank[f["severity"]], f["file"], f["line"]))
dest = OUT / "sweep_silent_failures.csv"
with open(dest, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["severity", "kind", "file", "line", "code", "why"])
    w.writeheader(); w.writerows(findings)

by_sev = {}
for f in findings: by_sev[f["severity"]] = by_sev.get(f["severity"], 0) + 1
print(f"{len(findings)} places to look across {len(list(AN.glob('*.R')))} R and "
      f"{len(list(AN.glob('*.py')))} Python scripts")
print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(by_sev.items(), key=lambda x: rank[x[0]])))
print()
for sev in ("high", "medium"):
    sel = [f for f in findings if f["severity"] == sev]
    if not sel: continue
    print(f"=== {sev.upper()} ===")
    for f in sel:
        loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
        print(f"  [{f['kind']}] {loc}")
        if f["code"]: print(f"      {f['code']}")
    print()
print(f"full list: {dest.relative_to(ROOT)}")
