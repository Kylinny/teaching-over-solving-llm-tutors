#!/usr/bin/env python3
"""Analyze teaching-versus-solving trade-offs from public MathTutorBench scores."""

from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "math_tutorbench_leaderboard.csv"
RESULTS_DIR = ROOT / "results"

SOLVING_COLS = [
    "problem_solving",
    "solution_correctness",
    "mistake_location",
    "mistake_correction",
]
PEDAGOGY_COLS = [
    "socratic_questioning",
    "scaffolding_win_rate",
    "pedagogy_if_win_rate",
    "scaffolding_hard",
    "pedagogy_if_hard",
]


def load_rows(path: Path) -> list[dict[str, float | str]]:
    rows: list[dict[str, float | str]] = []
    with path.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            parsed: dict[str, float | str] = {"model": row["model"]}
            for key, value in row.items():
                if key == "model":
                    continue
                parsed[key] = float(value)
            rows.append(parsed)
    return rows


def add_composite_metrics(rows: list[dict[str, float | str]]) -> list[dict[str, float | str]]:
    for row in rows:
        solving = mean(float(row[col]) for col in SOLVING_COLS)
        pedagogy = mean(float(row[col]) for col in PEDAGOGY_COLS)
        student_agency = mean(
            float(row[col])
            for col in [
                "socratic_questioning",
                "scaffolding_win_rate",
                "pedagogy_if_win_rate",
            ]
        )
        robustness = mean(
            float(row[col])
            for col in ["scaffolding_hard", "pedagogy_if_hard"]
        )
        row["solving_mean"] = round(solving, 3)
        row["pedagogy_mean"] = round(pedagogy, 3)
        row["student_agency_mean"] = round(student_agency, 3)
        row["hard_pedagogy_mean"] = round(robustness, 3)
        row["teaching_over_solving_gap"] = round(pedagogy - solving, 3)
    return rows


def rank_rows(rows: list[dict[str, float | str]], key: str) -> dict[str, int]:
    sorted_rows = sorted(rows, key=lambda r: float(r[key]), reverse=True)
    return {str(row["model"]): idx + 1 for idx, row in enumerate(sorted_rows)}


def pearson(xs: list[float], ys: list[float]) -> float:
    x_mean = mean(xs)
    y_mean = mean(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    x_denom = math.sqrt(sum((x - x_mean) ** 2 for x in xs))
    y_denom = math.sqrt(sum((y - y_mean) ** 2 for y in ys))
    if x_denom == 0 or y_denom == 0:
        return 0.0
    return numerator / (x_denom * y_denom)


def write_summary(rows: list[dict[str, float | str]]) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    solving_ranks = rank_rows(rows, "solving_mean")
    pedagogy_ranks = rank_rows(rows, "pedagogy_mean")

    for row in rows:
        model = str(row["model"])
        row["solving_rank"] = solving_ranks[model]
        row["pedagogy_rank"] = pedagogy_ranks[model]
        row["rank_delta"] = pedagogy_ranks[model] - solving_ranks[model]

    solving_scores = [float(row["solving_mean"]) for row in rows]
    pedagogy_scores = [float(row["pedagogy_mean"]) for row in rows]
    corr = round(pearson(solving_scores, pedagogy_scores), 3)

    top_positive_gap = sorted(
        rows, key=lambda r: float(r["teaching_over_solving_gap"]), reverse=True
    )[:3]
    top_negative_gap = sorted(
        rows, key=lambda r: float(r["teaching_over_solving_gap"])
    )[:3]

    summary = {
        "num_models": len(rows),
        "correlation_solving_vs_pedagogy": corr,
        "best_solving_model": max(rows, key=lambda r: float(r["solving_mean"]))["model"],
        "best_pedagogy_model": max(rows, key=lambda r: float(r["pedagogy_mean"]))["model"],
        "largest_positive_gap": [
            {
                "model": row["model"],
                "gap": row["teaching_over_solving_gap"],
                "solving_mean": row["solving_mean"],
                "pedagogy_mean": row["pedagogy_mean"],
            }
            for row in top_positive_gap
        ],
        "largest_negative_gap": [
            {
                "model": row["model"],
                "gap": row["teaching_over_solving_gap"],
                "solving_mean": row["solving_mean"],
                "pedagogy_mean": row["pedagogy_mean"],
            }
            for row in top_negative_gap
        ],
    }

    with (RESULTS_DIR / "summary.json").open("w") as f:
        json.dump(summary, f, indent=2)

    ordered_rows = sorted(rows, key=lambda r: float(r["pedagogy_mean"]), reverse=True)
    with (RESULTS_DIR / "composite_scores.csv").open("w", newline="") as f:
        fieldnames = [
            "model",
            "solving_mean",
            "pedagogy_mean",
            "student_agency_mean",
            "hard_pedagogy_mean",
            "teaching_over_solving_gap",
            "solving_rank",
            "pedagogy_rank",
            "rank_delta",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in ordered_rows:
            writer.writerow({key: row[key] for key in fieldnames})

    markdown_lines = [
        "# MathTutorBench Reanalysis",
        "",
        f"- Models analyzed: {len(rows)}",
        f"- Pearson correlation between solving and pedagogy composites: {corr}",
        f"- Best solving composite: {summary['best_solving_model']}",
        f"- Best pedagogy composite: {summary['best_pedagogy_model']}",
        "",
        "## Composite score table",
        "",
        "| Model | Solving | Pedagogy | Agency | Hard Pedagogy | Gap |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in ordered_rows:
        markdown_lines.append(
            "| {model} | {solving_mean:.3f} | {pedagogy_mean:.3f} | {student_agency_mean:.3f} | {hard_pedagogy_mean:.3f} | {teaching_over_solving_gap:+.3f} |".format(
                **row
            )
        )

    markdown_lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Positive gap means a model is relatively stronger at teaching-oriented tasks than solving-oriented tasks.",
            "- Negative gap means a model is relatively stronger at solving than at pedagogy.",
        ]
    )
    with (RESULTS_DIR / "report.md").open("w") as f:
        f.write("\n".join(markdown_lines) + "\n")


def write_svg(rows: list[dict[str, float | str]]) -> None:
    width = 760
    height = 520
    margin = 60
    x_min, x_max = 0.3, 0.8
    y_min, y_max = 0.0, 0.8

    def x_pos(value: float) -> float:
        return margin + (value - x_min) / (x_max - x_min) * (width - 2 * margin)

    def y_pos(value: float) -> float:
        return height - margin - (value - y_min) / (y_max - y_min) * (height - 2 * margin)

    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#8c564b", "#9467bd", "#17becf", "#7f7f7f"]
    circles = []
    labels = []
    for idx, row in enumerate(rows):
        x = x_pos(float(row["solving_mean"]))
        y = y_pos(float(row["pedagogy_mean"]))
        color = colors[idx % len(colors)]
        circles.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{color}" />')
        labels.append(
            f'<text x="{x + 8:.1f}" y="{y - 8:.1f}" font-size="12" fill="#222">{row["model"]}</text>'
        )

    axes = f"""
<line x1="{margin}" y1="{height - margin}" x2="{width - margin}" y2="{height - margin}" stroke="#333" stroke-width="2" />
<line x1="{margin}" y1="{margin}" x2="{margin}" y2="{height - margin}" stroke="#333" stroke-width="2" />
<text x="{width / 2:.1f}" y="{height - 18}" font-size="15" text-anchor="middle">Solving composite</text>
<text x="18" y="{height / 2:.1f}" font-size="15" text-anchor="middle" transform="rotate(-90 18,{height / 2:.1f})">Pedagogy composite</text>
"""

    ticks = []
    for tick in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:
        x = x_pos(tick)
        ticks.append(
            f'<line x1="{x:.1f}" y1="{height - margin}" x2="{x:.1f}" y2="{height - margin + 6}" stroke="#333" />'
        )
        ticks.append(
            f'<text x="{x:.1f}" y="{height - margin + 24}" font-size="11" text-anchor="middle">{tick:.1f}</text>'
        )
    for tick in [0.0, 0.2, 0.4, 0.6, 0.8]:
        y = y_pos(tick)
        ticks.append(f'<line x1="{margin - 6}" y1="{y:.1f}" x2="{margin}" y2="{y:.1f}" stroke="#333" />')
        ticks.append(
            f'<text x="{margin - 12}" y="{y + 4:.1f}" font-size="11" text-anchor="end">{tick:.1f}</text>'
        )

    diagonal = f'<line x1="{x_pos(0.3):.1f}" y1="{y_pos(0.3):.1f}" x2="{x_pos(0.8):.1f}" y2="{y_pos(0.8):.1f}" stroke="#999" stroke-dasharray="4 4" />'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
<rect width="100%" height="100%" fill="white" />
{axes}
{''.join(ticks)}
{diagonal}
{''.join(circles)}
{''.join(labels)}
</svg>
"""
    with (RESULTS_DIR / "solving_vs_pedagogy.svg").open("w") as f:
        f.write(svg)


def main() -> None:
    rows = load_rows(DATA_PATH)
    rows = add_composite_metrics(rows)
    write_summary(rows)
    write_svg(rows)
    print(f"Wrote results to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
