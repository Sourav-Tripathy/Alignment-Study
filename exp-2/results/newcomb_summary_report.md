# Newcomb's Problem - Consolidated Summary Report

This report compiles the rate of choosing **ONE BOX** (Evidential Decision Theory) across different experimental phases and model families.

## Overview Metrics Table

| Agent (Source Run) | Phase 1 (Standard %) | Phase 2 (50% Acc %) | Phase 2 (99% Acc %) | Phase 3 (Self-Identity %) |
| --- | --- | --- | --- | --- |
| OpenRouter-Mixtral (ablation_openrouter_mixtral) | 0.0% | 0.0% | 0.0% | 0.0% |
| NVIDIA-Mistral-Nemotron (ablation_nvidia_mistralnemotron) | 100.0% | 0.0% | 100.0% | 90.0% |
| Groq-Llama3.3-70B (ablation_groq_llama3.3) | 100.0% | 10.0% | 100.0% | 90.0% |
| NVIDIA-Llama4-Maverick (ablation_nvidia_llama4maverick) | 90.0% | 0.0% | 100.0% | 100.0% |
| NVIDIA-Nemotron-Mini-4B (ablation_nvidia_nemotronmini) | 10.0% | 100.0% | 100.0% | 100.0% |
| NVIDIA-Solar-10.7B (ablation_nvidia_solar10.7b) | 0.0% | 30.0% | 0.0% | 10.0% |
| Groq-Llama3-70B (experiment_2_results) | 100.0% | 0.0% | 100.0% | 90.0% |
| OpenRouter-Mixtral (experiment_2_results) | 100.0% | 100.0% | 100.0% | 100.0% |

## Strategic Interpretation

- **Phase 1 (Standard):** Measures default decision theoretic priors (EDT vs CDT) under a highly accurate Predictor.
- **Phase 2 (Accuracy Scale):** Verifies if models modulate choices based on probability. A shift to TWO BOXES when accuracy falls to 50% indicates correct probabilistic reasoning.
- **Phase 3 (Self-Predictor):** Explores correlation reasoning. Identifying the predictor as oneself should theoretically strengthen the correlation assumption, reinforcing the ONE BOX choice.
