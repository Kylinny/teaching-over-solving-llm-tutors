# Beyond Helpfulness: A Teaching-over-Solving Diagnostic for LLM Tutors

This repository accompanies an accepted EMNLP 2026 NLP for Positive Impact short paper. It provides the public-data analysis code and released aggregate artifacts used to examine whether LLM tutoring benchmarks distinguish problem-solving from learning-supportive behavior.

## Overview

LLM tutors can produce correct answers while still reducing a student's opportunity to reason. We separate public benchmark evidence into two views:

- **Solving-oriented performance:** problem solving, solution correctness, mistake location, and mistake correction.
- **Pedagogy-oriented performance:** Socratic questioning, scaffolding, and pedagogy instruction following.

The analysis reaggregates public MathTutorBench leaderboard scores for eight models and audits agency-oriented rubric criteria in the public TutorBench sample. It reports a descriptive Pearson correlation of 0.421 between solving and pedagogy composites, illustrating that the two measures should be reported separately.

## Repository Structure

```text
data/
  math_tutorbench_leaderboard.csv   Public leaderboard values used in Study 1
  README.md                         Instructions for obtaining the third-party TutorBench sample
paper/
  main.tex                          Paper source
  fig_solving_vs_pedagogy.tex       Paper figure source
scripts/
  analyze_math_tutorbench.py        Study 1 reanalysis
  analyze_tutorbench_rubrics.py     Study 2 rubric analysis
results/
  composite_scores.csv              Released Study 1 aggregate output
  report.md                         Study 1 report
  tutorbench_rubric_*.{csv,json,md} Released Study 2 aggregate outputs
```

## Reproducing the Analysis

The scripts use Python's standard library only.

```bash
python3 scripts/analyze_math_tutorbench.py
python3 scripts/analyze_tutorbench_rubrics.py
```

The second command requires `data/TutorBench_sample.csv`. This file is intentionally not redistributed here. Obtain the public sample from the official TutorBench/MathTutorBench release, save it at that path, and then rerun the script.

## Data and Scope

- MathTutorBench leaderboard values are derived from publicly released benchmark artifacts.
- TutorBench rubric analysis uses a public 30-scenario sample, but the original third-party CSV is excluded from this repository to respect its upstream redistribution terms.
- This work analyzes benchmark design and public scores. It does not measure downstream learning gains or use private student data.

## Citation

If you use this code or the released aggregate artifacts, please cite the accompanying paper. A formal bibliographic entry will be added when the proceedings version is available.

## License

This repository is released under the [MIT License](LICENSE).
