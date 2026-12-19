#!/usr/bin/env python3
"""Analyze public TutorBench sample rubrics for pedagogy and agency emphasis."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "TutorBench_sample.csv"
RESULTS_DIR = ROOT / "results"

AGENCY_DIMENSIONS = {
    "instruction_following",
    "student_level_calibration",
}
AGENCY_SKILLS = {
    "Asks questions to guide students",
    "Identifying correct steps by student",
    "Identifying Core difficulty/ misconception attribution",
}


def load_rows() -> list[dict[str, str]]:
    with DATA_PATH.open(newline="") as f:
        return list(csv.DictReader(f))


def normalize_use_case(batch: str) -> str:
    if batch.startswith("USE_CASE_1"):
        return "UC1_adaptive_explanation"
    if batch.startswith("USE_CASE_2"):
        return "UC2_assessment_feedback"
    if batch.startswith("USE_CASE_3"):
        return "UC3_active_learning"
    return batch


def parse_rubrics(raw: str) -> list[dict]:
    return json.loads(raw)


def summarize(rows: list[dict[str, str]]) -> dict:
    use_case_counts = Counter()
    rubric_counts = Counter()
    dim_counts = defaultdict(Counter)
    skill_counts = defaultdict(Counter)
    severity_counts = defaultdict(Counter)
    modality_counts = Counter()
    examples = []

    for row in rows:
        use_case = normalize_use_case(row["BATCH"])
        modality = "multimodal" if "MULTIMODAL" in row["BATCH"] else "text"
        modality_counts[(use_case, modality)] += 1
        use_case_counts[use_case] += 1
        rubrics = parse_rubrics(row["RUBRICS"])
        rubric_counts[use_case] += len(rubrics)

        for item in rubrics:
            attrs = item["attributes"]
            severity_counts[use_case][attrs.get("severity", "").strip()] += 1
            skill = attrs.get("tutoring_skill", "").strip()
            if skill:
                skill_counts[use_case][skill] += 1

            eval_dims = [part.strip() for part in attrs.get("eval_dimension", "").split(",") if part.strip()]
            for dim in eval_dims:
                dim_counts[use_case][dim] += 1

            if skill == "Asks questions to guide students" and len(examples) < 3:
                examples.append(
                    {
                        "use_case": use_case,
                        "subject": row["SUBJECT"],
                        "prompt": row["PROMPT"][:180],
                        "follow_up": row["FOLLOW_UP_PROMPT"][:180],
                        "criteria": item["criteria"][:220],
                    }
                )

    summary_rows = []
    for use_case in sorted(use_case_counts):
        total = rubric_counts[use_case]
        agency_hits = sum(dim_counts[use_case][dim] for dim in AGENCY_DIMENSIONS)
        agency_skill_hits = sum(skill_counts[use_case][skill] for skill in AGENCY_SKILLS)
        critical_hits = severity_counts[use_case]["critical"]
        summary_rows.append(
            {
                "use_case": use_case,
                "items": use_case_counts[use_case],
                "rubrics": total,
                "agency_dimension_density": round(agency_hits / total, 3) if total else 0.0,
                "agency_skill_density": round(agency_skill_hits / total, 3) if total else 0.0,
                "critical_density": round(critical_hits / total, 3) if total else 0.0,
                "top_dimension": dim_counts[use_case].most_common(1)[0][0],
                "top_skill": skill_counts[use_case].most_common(1)[0][0],
            }
        )

    return {
        "summary_rows": summary_rows,
        "dim_counts": {k: dict(v) for k, v in dim_counts.items()},
        "skill_counts": {k: dict(v) for k, v in skill_counts.items()},
        "severity_counts": {k: dict(v) for k, v in severity_counts.items()},
        "examples": examples,
        "modality_counts": {f"{k[0]}::{k[1]}": v for k, v in modality_counts.items()},
    }


def write_outputs(summary: dict) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)

    with (RESULTS_DIR / "tutorbench_rubric_summary.json").open("w") as f:
        json.dump(summary, f, indent=2)

    with (RESULTS_DIR / "tutorbench_use_case_summary.csv").open("w", newline="") as f:
        fieldnames = [
            "use_case",
            "items",
            "rubrics",
            "agency_dimension_density",
            "agency_skill_density",
            "critical_density",
            "top_dimension",
            "top_skill",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in summary["summary_rows"]:
            writer.writerow(row)

    lines = [
        "# TutorBench Rubric Analysis",
        "",
        "This analysis uses the public 30-example TutorBench sample to inspect what kinds of tutoring behavior are explicitly valued in the benchmark rubrics.",
        "",
        "## Use-case summary",
        "",
        "| Use case | Items | Rubrics | Agency-dimension density | Agency-skill density | Critical density | Top dimension | Top skill |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for row in summary["summary_rows"]:
        lines.append(
            "| {use_case} | {items} | {rubrics} | {agency_dimension_density:.3f} | {agency_skill_density:.3f} | {critical_density:.3f} | {top_dimension} | {top_skill} |".format(
                **row
            )
        )

    lines.extend(
        [
            "",
            "## Qualitative examples of agency-oriented rubric criteria",
            "",
        ]
    )
    for idx, ex in enumerate(summary["examples"], start=1):
        lines.extend(
            [
                f"### Example {idx}",
                f"- Use case: {ex['use_case']}",
                f"- Subject: {ex['subject']}",
                f"- Prompt: {ex['prompt']}...",
                f"- Follow-up: {ex['follow_up']}...",
                f"- Rubric criterion: {ex['criteria']}...",
                "",
            ]
        )

    with (RESULTS_DIR / "tutorbench_rubric_report.md").open("w") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    rows = load_rows()
    summary = summarize(rows)
    write_outputs(summary)
    print(f"Wrote TutorBench rubric analysis to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
