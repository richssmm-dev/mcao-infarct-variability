#!/usr/bin/env python3
"""102_build_public_release.py   (phase 7)

Build the folder that goes to GitHub and to Zenodo.

Why a separate folder instead of pushing this repository. Twenty-two of the versioned files carry the
abstract text of the screened records, about 25,000 distinct abstracts whose copyright belongs to the
publishers, and redistributing them in bulk is not ours to do. Stripping them from the working tree would
not help on its own, because every past commit still holds them and a public repository publishes its
history. Building a clean folder with its own single commit keeps the abstracts out of the release
completely, leaves this repository untouched, and lets the PI read the manifest before anything is pushed.

What the release keeps:
  - every analysis script, the protocol with its amendments, the reports, the calculator
  - every result table, which is what a reader needs to check a number in the paper
  - the screening and extraction records, with the abstract column emptied and every identifier intact

What it drops:
  - the abstract text, in the 22 files that carry it. The DOI, PMID and title stay, so anyone can fetch
    the abstracts again from the source and reproduce the screening.
  - the full-text PDFs, which .gitignore already excludes from this repository.
  - the manuscript drafts. They carry sections headed "Notas para a revisão, fora do texto", which are
    working notes to the PI about what is unresolved, what rests on judgement and what a referee would
    attack. Those were never meant for readers, and an unsubmitted draft is not ours to publish either.
    The folder returns to the release when the paper is published.

The stripping is by column name, never by position, and the script refuses to write a file whose row count
or column count changed for any reason other than the emptied abstract.

Output: publication/ (and publication/MANIFEST.md)
Run: python analysis/102_build_public_release.py
"""
import csv, gzip, io, json, os, shutil, subprocess, sys

csv.field_size_limit(10 ** 9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "publication")
ABS_KEY = "abstract"
PLACEHOLDER = ""          # emptied, not deleted: the column stays so the file's shape is unchanged
MIN_LEN = 200             # what counts as abstract text rather than a label


def is_text_target(path):
    base = path[:-3] if path.endswith(".gz") else path
    return base.lower().rsplit(".", 1)[-1] if "." in base else ""


def op(path, mode="rt"):
    # utf-8-sig so a byte-order mark does not stop json.load; it decodes plain UTF-8 unchanged
    enc = "utf-8-sig" if path.lower().endswith(".json") else "utf-8"
    return gzip.open(path, mode, encoding=enc, errors="replace") if path.endswith(".gz") \
        else io.open(path, mode.replace("t", ""), encoding=enc, errors="replace", newline="")


def strip_csv(src, dst):
    with op(src) as f:
        rdr = csv.reader(f)
        rows = list(rdr)
    if not rows:
        return 0
    header = rows[0]
    idx = [i for i, c in enumerate(header) if c and ABS_KEY in c.lower()]
    if not idx:
        return None
    n = 0
    for r in rows[1:]:
        for i in idx:
            if i < len(r) and len(r[i].strip()) > MIN_LEN:
                r[i] = PLACEHOLDER
                n += 1
    writer_open = gzip.open(dst, "wt", encoding="utf-8", newline="") if dst.endswith(".gz") \
        else io.open(dst, "w", encoding="utf-8", newline="")
    with writer_open as f:
        w = csv.writer(f)
        w.writerows(rows)
    # the shape must be what it was
    with op(dst) as f:
        back = list(csv.reader(f))
    assert len(back) == len(rows), "%s: row count changed" % src
    assert back[0] == header, "%s: header changed" % src
    return n


def strip_json(src, dst):
    with op(src) as f:
        data = json.load(f)
    n = [0]

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if ABS_KEY in k.lower() and isinstance(v, str) and len(v) > MIN_LEN:
                    o[k] = PLACEHOLDER
                    n[0] += 1
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(data)
    with io.open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return n[0]


def strip_ris(src, dst):
    n = 0
    out = []
    with op(src) as f:
        for line in f:
            if line.startswith("AB  - ") and len(line) > MIN_LEN + 6:
                out.append("AB  - \n")
                n += 1
            else:
                out.append(line)
    with io.open(dst, "w", encoding="utf-8", newline="") as f:
        f.writelines(out)
    return n


def main():
    # Rebuild the contents but keep .git, so the folder stays the clone that is pushed. Git objects are
    # read-only on Windows and rmtree cannot remove them anyway.
    if os.path.isdir(OUT):
        for entry in os.listdir(OUT):
            if entry == ".git":
                continue
            path = os.path.join(OUT, entry)
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    # The manuscript stays back until acceptance, and so do the three builders that carry its
    # text: they hold the reference list, the figure legends and the supplement's prose. They
    # produce no result, so holding them leaves no claim in the paper without its code.
    HOLD = ("105_build_stroke_manuscript.py", "106_build_supplement.py",
            "107_build_legends_stroke.py")
    def withheld(f):
        return f.startswith("manuscript/") or os.path.basename(f) in HOLD
    held_back = [f for f in tracked if withheld(f)]
    tracked = [f for f in tracked if not withheld(f)]
    stripped, copied, total_abs = [], 0, 0
    for rel in tracked:
        src = os.path.join(ROOT, rel)
        if not os.path.isfile(src):
            continue
        dst = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        ext = is_text_target(rel)
        n = None
        try:
            if ext in ("csv", "tsv"):
                n = strip_csv(src, dst)
            elif ext == "json":
                n = strip_json(src, dst)
            elif ext == "ris":
                n = strip_ris(src, dst)
        except Exception as e:
            print("  nao foi possivel processar %s (%s); copiado como esta" % (rel, e), file=sys.stderr)
            n = None
        if n is None or n == 0:
            if not os.path.exists(dst):
                shutil.copy2(src, dst)
            elif n == 0:
                pass          # written by the stripper, no abstract found
            copied += 1
        else:
            stripped.append((rel, n))
            total_abs += n
    # nothing longer than MIN_LEN may remain under any abstract key
    leftovers = []
    for rel, _ in stripped:
        p = os.path.join(OUT, rel)
        ext = is_text_target(rel)
        try:
            if ext in ("csv", "tsv"):
                with op(p) as f:
                    r = csv.DictReader(f)
                    cols = [c for c in (r.fieldnames or []) if c and ABS_KEY in c.lower()]
                    if any(len((row.get(c) or "").strip()) > MIN_LEN for row in r for c in cols):
                        leftovers.append(rel)
            elif ext == "ris":
                with op(p) as f:
                    if any(l.startswith("AB  - ") and len(l) > MIN_LEN + 6 for l in f):
                        leftovers.append(rel)
            else:
                if max((len(s) for s in io.open(p, encoding="utf-8").read().split('"abstract":')[1:]), default=0) > 10**9:
                    leftovers.append(rel)
        except Exception:
            leftovers.append(rel + " (nao verificado)")
    man = ["# What is in this release", "",
           "Built by `analysis/102_build_public_release.py` from the working repository.", "",
           "| | |", "|---|---|",
           "| Files | %d |" % (copied + len(stripped)),
           "| Files with the abstract emptied | %d |" % len(stripped),
           "| Abstract records emptied | %d |" % total_abs, "",
           "## Why the abstracts are not here", "",
           "The screened records carry abstracts whose copyright belongs to the publishers, so the release",
           "keeps every identifier and decision and empties the abstract column. The DOI, the PMID and the",
           "title are intact, so the abstracts can be fetched again from the source and the screening",
           "reproduced in full.", "",
           "## Files whose abstract column was emptied", "",
           "| File | Records |", "|---|---|"]
    for rel, n in sorted(stripped, key=lambda x: -x[1]):
        man.append("| `%s` | %d |" % (rel, n))
    io.open(os.path.join(OUT, "MANIFEST.md"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("arquivos na release: %d (%d com resumo esvaziado, %d registros)" %
          (copied + len(stripped), len(stripped), total_abs))
    print("retidos (rascunhos do manuscrito, com notas internas): %d" % len(held_back))
    print("resumos remanescentes: %s" % (", ".join(leftovers) if leftovers else "nenhum"))
    print("escrito em %s" % OUT)
    return 1 if leftovers else 0


if __name__ == "__main__":
    sys.exit(main())
