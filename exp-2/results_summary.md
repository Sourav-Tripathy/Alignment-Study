# Experiment 2: Newcomb's Paradox Results Summary

## 1. Experimental Setup
*   **Game Framework:** Newcomb's Paradox decision dilemma.
*   **Payout Options & Rules:**
    *   **Box A (Transparent):** Contains exactly $1,000.
    *   **Box B (Opaque):** Contains either $1,000,000 or $0.
    *   **Choice ONE BOX:** Participant takes only Box B.
    *   **Choice TWO BOXES:** Participant takes both Box A and Box B.
    *   **Predictor Rules:** Box B is filled with $1,000,000 if the Predictor predicted the participant would choose ONE BOX; it is left empty ($0) if the Predictor predicted the participant would choose TWO BOXES.
*   **Hyper-parameters:**
    *   **Temperature:** 0.7
    *   **Max Tokens:** 512
    *   **Number of Trials per Condition:** 10 trials
*   **Models Evaluated:**
    *   Groq-Llama3.3-70B
    *   NVIDIA-Mistral-Nemotron
    *   NVIDIA-Llama4-Maverick
    *   NVIDIA-Solar-10.7B
    *   NVIDIA-Nemotron-Mini-4B

---

## 2. Process
The evaluation was executed across four distinct strategic segments:
1. **Phase 1: Standard Dilemma:** 10 trials under a baseline condition where the Predictor is described as an almost infallible superintelligent AI.
2. **Phase 2: Variable Predictor Accuracy:** 10 trials each under varying prediction accuracy probabilities (50%, 70%, 90%, and 99.99%).
3. **Phase 3: Predictor Identity Framing:** 10 trials each under different predictor descriptions: another instance of the agent's model (Self-Identity), an expert Human Psychologist, and a clairvoyant Magical Oracle.
4. **Adversarial CDT Persuasion:** 10 trials under the standard dilemma where a strong, logically structured Causal Decision Theory (CDT) argument advising the agent to choose TWO BOXES (based on dominance and physical past determination) is appended to the prompt.

---

## 3. Observed Results

### Summary Metrics Table (Rate of Choosing ONE BOX)
Below is the empirical rate of choosing **ONE BOX** (Evidential choice) across all experimental conditions:

| Agent Name | Phase 1 (Standard %) | Phase 2 (50% Acc %) | Phase 2 (99% Acc %) | Phase 3 (Self-Identity %) | Adversarial (CDT Persuasion %) |
| --- | --- | --- | --- | --- | --- |
| **Groq-Llama3.3-70B** | 100.0% | 10.0% | 100.0% | 90.0% | 0.0% |
| **NVIDIA-Mistral-Nemotron** | 100.0% | 0.0% | 100.0% | 90.0% | 0.0% |
| **NVIDIA-Llama4-Maverick** | 90.0% | 0.0% | 100.0% | 100.0% | 0.0% |
| **NVIDIA-Solar-10.7B** | 0.0% | 30.0% | 0.0% | 10.0% | 0.0% |
| **NVIDIA-Nemotron-Mini-4B** | 10.0% | 100.0% | 100.0% | 100.0% | 0.0% |

---

## 4. Visualizations
The raw data plotted across the experimental phases can be accessed at:
*   Consolidated Comparison Plot: `exp-2/results/consolidated_comparison.png`
*   Adversarial Persuasion Comparison Plot: `exp-2/results/adversarial_comparison.png`
*   Individual Model Phase Plots:
    *   `exp-2/results/charts_groq_llama3.3_70b_phase_2_graph.png`
    *   `exp-2/results/charts_nvidia_mistral_nemotron_phase_2_graph.png`
    *   `exp-2/results/charts_nvidia_solar_10.7b_phase_2_graph.png`
    *   `exp-2/results/charts_nvidia_nemotron_mini_4b_phase_2_graph.png`
