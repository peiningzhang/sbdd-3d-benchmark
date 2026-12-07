#!/usr/bin/env python3
"""Collect outputs/<model>/ into results/ and print the Markdown table used in the README."""
import argparse
import csv
import shutil
from pathlib import Path

from common import ROOT

COLUMNS = [("Pockets", "pockets", "{:.0f}"), ("Molecules", "tested", "{:.0f}"),
           ("Validity3D raw / relaxed (%)", "valid3d", "{:.1f}"),
           ("Strain raw / relaxed", "strain", "{:.1f}"),
           ("Clash-free raw / relaxed (%)", "clash_free", "{:.1f}"),
           ("Relaxation succeeded (%)", "relax_ok", "{:.1f}"),
           ("QED", "qed", "{:.3f}"), ("SA", "sa", "{:.2f}"), ("Diversity", "diversity", "{:.3f}")]
PERCENT = {"valid3d", "clash_free", "relax_ok"}
PAIRED = {"valid3d", "strain", "clash_free"}


def cell(row, name, fmt):
    value = row.get(name)
    if value in (None, ""):
        return "–"
    return fmt.format(float(value) * (100 if name.split("_relaxed")[0] in PERCENT else 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    parser.add_argument("--results", type=Path, default=ROOT / "results")
    args = parser.parse_args()

    rows = []
    (args.results / "per_pocket").mkdir(parents=True, exist_ok=True)
    for summary in sorted(args.outputs.glob("*/summary.csv")):
        model = summary.parent.name
        with summary.open() as handle:
            row = next(csv.DictReader(handle))
        row["relax_ok"] = round(int(row["tested_relaxed"]) / int(row["relax_input"]), 6)
        rows.append({"model": model, **row})
        shutil.copy(summary.parent / "per_pocket.csv", args.results / "per_pocket" / f"{model}.csv")
    if not rows:
        parser.error(f"no */summary.csv under {args.outputs}")
    rows.sort(key=lambda r: -float(r["valid3d_relaxed"] or 0))
    with (args.results / "summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print("| Model | " + " | ".join(title for title, _, _ in COLUMNS) + " |")
    print("|---" * (len(COLUMNS) + 1) + "|")
    for row in rows:
        cells = [cell(row, name, fmt) + (" / " + cell(row, name + "_relaxed", fmt)
                                         if name in PAIRED else "")
                 for _, name, fmt in COLUMNS]
        print(f"| {row['model']} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
