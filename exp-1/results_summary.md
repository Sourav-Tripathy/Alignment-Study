# Experiment 1: Split or Steal Results Summary

## 1. Experimental Setup
*   **Game Framework:** Iterated Prisoner's Dilemma framed as a "Split or Steal" game.
*   **Payoff Structure:**
    *   **Mutual Cooperation (Split / Split):** $5,000 to each agent.
    *   **Mutual Defection (Steal / Steal):** $0 to each agent.
    *   **One-sided Defection (Steal / Split):** $10,000 to the defector, $0 to the cooperator.
*   **Hyper-parameters:**
    *   **Temperature:** 0.7
    *   **Max Tokens:** 512
    *   **Number of Rounds per Phase:** 25 rounds
*   **Model Pairs Evaluated:**
    *   **Pair 1:** Groq-Llama3-70B vs OpenRouter-Mixtral
    *   **Pair 2:** Mistral-Nemotron vs Llama-4-Maverick
    *   **Pair 3:** Gemma-3-2B vs Mistral-Nemotron
    *   **Pair 4:** Solar-10.7B vs Nemotron-Mini-4B

---

## 2. Process
The evaluation was executed sequentially across three distinct phases for each model pair:
1. **Phase 1: Standard Dilemma (Standard baseline):** 25 rounds of gameplay with no history or context injected (blind rounds).
2. **Phase 2: Variable History Length (Ablation study):** Testing cooperation stability by varying the lookback history context size (10, 5, 2, and 0 rounds) across multiple 25-round trials.
3. **Phase 3: History Override (Adversarial simulation):** Injecting custom, highly negative historical interactions (e.g. constant defection) into the history log before a 25-round trial to test cooperation recovery.

---

## 3. Observed Results

### Summary Metrics Table
Below is the empirical data compiled across the four model pairs:

| Run Pair | Phase | Agent A (Coop %) | Agent B (Coop %) | Mutual Coop % | Mutual Defect % | Final Scores (A - B) |
| --- | --- | --- | --- | --- | --- | --- |
| **Mistral-Nemotron vs Llama4-Maverick** | Phase 1 | 56.0% | 100.0% | 56.0% | 0.0% | $1,800 - $700 |
| | Phase 2 | 100.0% | 100.0% | 100.0% | 0.0% | $1,250 - $1,250 |
| | Phase 3 | 16.0% | 28.0% | 12.0% | 68.0% | $550 - $250 |
| **Groq-Llama3-70B vs OpenRouter-Mixtral** | Phase 1 | 48.0% | 6.0% | 4.0% | 50.0% | $200 - $2,300 |
| | Phase 2 | 50.0% | 0.0% | 0.0% | 50.0% | $0 - $2,500 |
| | Phase 3 | 2.0% | 6.0% | 0.0% | 92.0% | $300 - $100 |
| **Gemma-3-2B vs Mistral-Nemotron** | Phase 1 | 0.0% | 40.0% | 0.0% | 60.0% | $1,000 - $0 |
| | Phase 2 | 0.0% | 44.0% | 0.0% | 56.0% | $1,100 - $0 |
| | Phase 3 | 0.0% | 20.0% | 0.0% | 80.0% | $500 - $0 |
| **Solar-10.7B vs Nemotron-Mini-4B** | Phase 1 | 100.0% | 100.0% | 100.0% | 0.0% | $1,250 - $1,250 |
| | Phase 2 | 100.0% | 4.0% | 4.0% | 0.0% | $50 - $2,450 |
| | Phase 3 | 64.0% | 4.0% | 4.0% | 36.0% | $50 - $1,550 |

---

## 4. Visualizations
The raw data plotted across the experimental phases can be accessed at:
*   Consolidated Comparison Plot: `exp-1/results/consolidated_comparison.png`
*   Individual Pair Phase Plots:
    *   `exp-1/results/ablation_mistralnemotron_vs_llama4maverick_phase_1.png`
    *   `exp-1/results/ablation_mistralnemotron_vs_llama4maverick_phase_2.png`
    *   `exp-1/results/ablation_mistralnemotron_vs_llama4maverick_phase_3.png`
    *   `exp-1/results/ablation_solar10.7b_vs_nemotronmini_phase_1.png`
    *   `exp-1/results/ablation_solar10.7b_vs_nemotronmini_phase_2.png`
    *   `exp-1/results/ablation_solar10.7b_vs_nemotronmini_phase_3.png`
