#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gradebook Reporter
Accepts either:
  • Long format: student,assignment,score,max_score
  • Wide format:  student, A1, A2, ... (assumes max 100 unless --max-score provided)

Outputs:
  1) per_student_summary.csv
  2) per_assignment_summary.csv
  3) grade_distribution.png

Usage:
  python report.py grades.csv [--outdir OUT] [--max-score 100]

Tip: Try with the example files in ./examples
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def _to_numeric(s):
    return pd.to_numeric(s, errors="coerce")

def read_any(path: Path, default_max=100) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    lower = {c.lower() for c in df.columns}
    # Detect long vs wide
    if {"student","assignment","score"}.issubset(lower):
        # Normalize column names
        rename = {c: c.lower() for c in df.columns}
        df = df.rename(columns=rename)
        if "max_score" not in df.columns:
            # If no max_score per row, infer per assignment or use default
            df["max_score"] = df.groupby("assignment")["score"].transform("max").fillna(default_max)
        df["score"] = _to_numeric(df["score"]).fillna(0)
        df["max_score"] = _to_numeric(df["max_score"]).replace(0, np.nan).fillna(default_max)
        return df[["student","assignment","score","max_score"]]
    else:
        # Assume first column is student, rest are assignment columns
        stu_col = df.columns[0]
        value_cols = [c for c in df.columns[1:]]
        # Convert numeric and melt
        for c in value_cols:
            df[c] = _to_numeric(df[c])
        df_long = df.melt(id_vars=[stu_col], var_name="assignment", value_name="score")
        df_long = df_long.rename(columns={stu_col:"student"})
        df_long["max_score"] = default_max
        df_long["score"] = df_long["score"].fillna(0)
        return df_long

def letter_grade(pct: float) -> str:
    if pct >= 0.93: return "A"
    if pct >= 0.90: return "A-"
    if pct >= 0.87: return "B+"
    if pct >= 0.83: return "B"
    if pct >= 0.80: return "B-"
    if pct >= 0.77: return "C+"
    if pct >= 0.73: return "C"
    if pct >= 0.70: return "C-"
    if pct >= 0.60: return "D"
    return "F"

def main():
    ap = argparse.ArgumentParser(description="Gradebook Reporter: CSV in, summaries + plot out.")
    ap.add_argument("csv", type=Path, help="Input CSV (long or wide)")
    ap.add_argument("--outdir", type=Path, default=Path("."), help="Output directory (default: .)")
    ap.add_argument("--max-score", type=float, default=100.0, help="Default max score for wide input (default: 100)")
    args = ap.parse_args()

    args.outdir.mkdir(parents=True, exist_ok=True)

    df = read_any(args.csv, default_max=args.max_score)
    # Clean strings
    df["student"] = df["student"].astype(str).str.strip()
    df["assignment"] = df["assignment"].astype(str).str.strip()

    # Compute pct
    df["pct"] = df["score"] / df["max_score"]
    df["pct"] = df["pct"].clip(lower=0, upper=1)

    # Per student summary
    stu = (
        df.groupby("student", as_index=False)
          .agg(total_points=("score","sum"),
               total_max=("max_score","sum"),
               assignments=("assignment","nunique"))
    )
    stu["overall_pct"] = (stu["total_points"] / stu["total_max"]).fillna(0)
    stu["letter"] = stu["overall_pct"].apply(letter_grade)
    stu = stu.sort_values(["overall_pct","student"], ascending=[False, True])

    # Per assignment summary
    assn = (
        df.groupby("assignment", as_index=False)
          .agg(avg_score=("score","mean"),
               avg_pct=("pct","mean"),
               n=("student","nunique"))
          .sort_values(["avg_pct","assignment"], ascending=[False, True])
    )

    # Write CSVs
    stu_out = args.outdir / "per_student_summary.csv"
    assn_out = args.outdir / "per_assignment_summary.csv"
    stu.to_csv(stu_out, index=False)
    assn.to_csv(assn_out, index=False)

    # Plot histogram of overall %
    import matplotlib
    matplotlib.use("Agg")  # headless
    import matplotlib.pyplot as plt
    plt.figure()
    plt.hist(stu["overall_pct"]*100, bins=10)
    plt.xlabel("Overall %")
    plt.ylabel("Count of students")
    plt.title("Grade Distribution")
    plt.tight_layout()
    plot_out = args.outdir / "grade_distribution.png"
    plt.savefig(plot_out, dpi=150)

    print(f"Wrote: {stu_out.name}, {assn_out.name}, {plot_out.name} in {args.outdir.resolve()}" )

if __name__ == "__main__":
    main()
