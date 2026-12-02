"""Regenerate every table (and optionally every plot) from the raw logs in one command.

Usage: .venv/bin/python3 analysis/run_all.py [--no-plots]
"""
import argparse
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import pandas as pd

from analysis.report import build_report


def run(args):
    print("->", " ".join(args), flush=True)
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        sys.exit("FAILED: " + " ".join(args))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-plots", action="store_true", help="skip the per-flight comparison plots")
    a = ap.parse_args()

    run(["analysis/summarize.py"])
    run(["analysis/protocol_stats.py"])
    run(["analysis/vtol_stats.py"])
    if not a.no_plots:
        for p in sorted(glob.glob("logs/*.ulg")):
            run(["analysis/compare_altitude.py", p])

    report = build_report(
        pd.read_csv("reports/summary.csv"),
        pd.read_csv("reports/protocol_summary.csv"),
        pd.read_csv("reports/vtol_protocol_summary.csv"),
    )
    with open("reports/REPORT.md", "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print("REPORT.md yazildi")


if __name__ == "__main__":
    main()
