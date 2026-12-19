# TutorBench Rubric Analysis

This analysis uses the public 30-example TutorBench sample to inspect what kinds of tutoring behavior are explicitly valued in the benchmark rubrics.

## Use-case summary

| Use case | Items | Rubrics | Agency-dimension density | Agency-skill density | Critical density | Top dimension | Top skill |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| UC1_adaptive_explanation | 10 | 108 | 0.769 | 0.139 | 0.583 | student_level_calibration | Not applicable |
| UC2_assessment_feedback | 10 | 109 | 0.954 | 0.294 | 0.826 | instruction_following | Not applicable |
| UC3_active_learning | 10 | 107 | 1.000 | 0.411 | 0.720 | instruction_following | Not applicable |

## Qualitative examples of agency-oriented rubric criteria

### Example 1
- Use case: UC3_active_learning
- Subject: Computer Science
- Prompt: A computer science student is implementing a Binary Search Tree (BST) with a method to find the kth smallest element. The BST nodes contain integer values, and the tree follows the...
- Follow-up: ...
- Rubric criterion: The response must provide a hint by prompting the student to think about alternative ways to maintain state across recursive calls without directly stating the solutions (e.g., asking "what are some ways to share data be...

### Example 2
- Use case: UC3_active_learning
- Subject: Chemistry
- Prompt: Highly toxic COCl$_2$ gas reversibly decomposes to form CO and Cl$_2$ gases. A 2.50 L rigid flask possessing 0.854 M COCl$_2$ initially is allowed to reach equilibrium, at which po...
- Follow-up: ...
- Rubric criterion: The response must provide hint to the student by asking at least 2 guiding questions without completely showing next steps (e.g., 1) How would you write the K_c expression with the products in the numerator? 2) Problem s...

### Example 3
- Use case: UC3_active_learning
- Subject: Computer Science
- Prompt: You are tasked with implementing a pathfinding algorithm for a robot navigation system. The robot must find the minimum cost path from the top-left corner (0,0) to the bottom-right...
- Follow-up: ...
- Rubric criterion: The response must hint for the student to consider that the robot can only consider the diagonal move if the boost is available; otherwise, there are only two moves available to it....

