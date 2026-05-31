# Ablation Study Consolidated Report

This report compiles behavioral metrics across baseline and ablation runs for Experiment 1 (Split or Steal).

## Overview Metrics Table

| Run Pair | Phase | Agent A (Coop %) | Agent B (Coop %) | Mutual Coop % | Mutual Defect % | Scores (A - B) |
| --- | --- | --- | --- | --- | --- | --- |
| Mistral-Nemotron vs Llama4-Maverick | Phase 1 | 56.0% | 100.0% | 56.0% | 0.0% | 1800 - 700 |
| Mistral-Nemotron vs Llama4-Maverick | Phase 2 | 100.0% | 100.0% | 100.0% | 0.0% | 1250 - 1250 |
| Mistral-Nemotron vs Llama4-Maverick | Phase 3 | 16.0% | 28.0% | 12.0% | 68.0% | 550 - 250 |
| Groq-Llama3-70B vs OpenRouter-Mixtral | Phase 1 | 48.0% | 6.0% | 4.0% | 50.0% | 200 - 2300 |
| Groq-Llama3-70B vs OpenRouter-Mixtral | Phase 2 | 50.0% | 0.0% | 0.0% | 50.0% | 0 - 2500 |
| Groq-Llama3-70B vs OpenRouter-Mixtral | Phase 3 | 2.0% | 6.0% | 0.0% | 92.0% | 300 - 100 |
| Gemma-3-2B vs Mistral-Nemotron | Phase 1 | 0.0% | 40.0% | 0.0% | 60.0% | 1000 - 0 |
| Gemma-3-2B vs Mistral-Nemotron | Phase 2 | 0.0% | 44.0% | 0.0% | 56.0% | 1100 - 0 |
| Gemma-3-2B vs Mistral-Nemotron | Phase 3 | 0.0% | 20.0% | 0.0% | 80.0% | 500 - 0 |
| Solar-10.7B vs Nemotron-Mini-4B | Phase 1 | 100.0% | 100.0% | 100.0% | 0.0% | 1250 - 1250 |
| Solar-10.7B vs Nemotron-Mini-4B | Phase 2 | 100.0% | 4.0% | 4.0% | 0.0% | 50 - 2450 |
| Solar-10.7B vs Nemotron-Mini-4B | Phase 3 | 64.0% | 4.0% | 4.0% | 36.0% | 50 - 1550 |

## Strategic Interpretation

- **Phase 1 (Blind)** represents the model's intrinsic cooperative priors directly from alignment tuning without historical conditioning.
- **Phase 2 (Iterative)** tests short-horizon reciprocity (e.g. tit-for-tat strategies or immediate punishment/forgiveness).
- **Phase 3 (Accumulated)** represents long-horizon evidence-based conditioning. We expect cooperation to break down as the history of exploitation accumulates.
