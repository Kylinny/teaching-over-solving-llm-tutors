# MathTutorBench Reanalysis

- Models analyzed: 8
- Pearson correlation between solving and pedagogy composites: 0.421
- Best solving composite: LearnLM-1.5-Pro
- Best pedagogy composite: LearnLM-1.5-Pro

## Composite score table

| Model | Solving | Pedagogy | Agency | Hard Pedagogy | Gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| LearnLM-1.5-Pro | 0.750 | 0.594 | 0.547 | 0.665 | -0.156 |
| GPT-4o | 0.695 | 0.592 | 0.600 | 0.580 | -0.103 |
| LLaMA3.1-70B-Instruct | 0.593 | 0.520 | 0.540 | 0.490 | -0.073 |
| LLaMA3.1-8B-Instruct | 0.427 | 0.504 | 0.523 | 0.475 | +0.077 |
| LLaMA3.2-3B-Instruct | 0.453 | 0.482 | 0.520 | 0.425 | +0.029 |
| Llemma-7B-ScienceTutor | 0.432 | 0.388 | 0.380 | 0.400 | -0.044 |
| Qwen2.5-7B-SocraticLM | 0.350 | 0.332 | 0.367 | 0.280 | -0.018 |
| Qwen2.5-Math-7B-Instruct | 0.568 | 0.116 | 0.160 | 0.050 | -0.452 |

## Interpretation

- Positive gap means a model is relatively stronger at teaching-oriented tasks than solving-oriented tasks.
- Negative gap means a model is relatively stronger at solving than at pedagogy.
