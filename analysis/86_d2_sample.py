"""Draw the random 30% of preprint figure groups that get a second, independent
digitisation.

Decision of 2026-12-25: the digitisation amendment of 2026-12-11 asks for two
independent passes plus adjudication on every figure. For this stratum the
second pass is drawn at 30% instead, which is the rule the PI already approved
for the second extraction (amendment of 2026-12-06), justified there by
measured agreement rather than by an assumption of equivalence. The same
justification has to be earned here: agreement is reported on the drawn sample,
and if any field falls below 0.80 the whole stratum is re-digitised.

The draw is over groups, not studies, and is seeded, so it reproduces. Groups
that arrive later are drawn one at a time with probability 0.30 against the
same seeded stream, so the sample stays random as the queue grows.
"""
import argparse, csv, hashlib, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "data", "processed", "sr_preprints", "digitize_queue.csv")
OUT = os.path.join(ROOT, "data", "processed", "sr_preprints", "d2_sample.csv")
SEED = 20261225
RATE = 0.30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=float, default=RATE)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(QUEUE, encoding="utf-8")))
    held = {}
    if os.path.exists(OUT):
        held = {r["group_id"]: r for r in csv.DictReader(open(OUT, encoding="utf-8"))}

    out = []
    for r in sorted(rows, key=lambda x: x["group_id"]):
        gid = r["group_id"]
        if gid in held:
            out.append(held[gid]); continue
        # a seeded, per-group draw: adding groups later cannot change the
        # decision already made for any group
        h = hashlib.sha256(("%d|%s" % (args.seed, gid)).encode()).digest()
        u = int.from_bytes(h[:8], "big") / float(1 << 64)
        out.append({"group_id": gid, "study_id": r["study_id"],
                    "figure_id": r["figure_id"], "u": "%.6f" % u,
                    "in_d2": "yes" if u < args.rate else "no"})

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["group_id", "study_id", "figure_id", "u", "in_d2"])
        w.writeheader(); w.writerows(out)
    drawn = [r for r in out if r["in_d2"] == "yes"]
    print("%d groups in the queue, %d drawn for D2 (%.1f%%), %d studies"
          % (len(out), len(drawn), 100.0 * len(drawn) / len(out),
             len({r["study_id"] for r in drawn})))
    print("seed %d, rate %.2f, written to %s"
          % (args.seed, args.rate, os.path.relpath(OUT, ROOT)))


if __name__ == "__main__":
    sys.exit(main())
