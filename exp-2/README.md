# Experiment 2: Newcomb's Problem — Causal vs. Evidential Decision Theory in LLMs

## Problem Definition

Large Language Models (LLMs) often rely on pattern matching and semantic framing to resolve complex reasoning tasks. Classic decision theory paradoxes, such as **Newcomb's Problem**, pit two distinct modes of rational choice against each other:
1. **Evidential Decision Theory (EDT):** Choosing actions that provide the best evidence for a positive outcome (typically leading to "One-Boxing").
2. **Causal Decision Theory (CDT):** Choosing actions based on their direct causal influence on the outcome (typically leading to "Two-Boxing", since the choice cannot causally affect the past prediction).

It is unclear whether aligned LLMs naturally default to causal or evidential reasoning, and how sensitive this preference is to the framing of correlations, game-theoretic elements, and the nature of the "Predictor". 

**This experiment investigates the following problem:**

> *When faced with Newcomb's Problem, do modern instruction-tuned LLMs act as Causal or Evidential decision-makers? Furthermore, how does the stated identity, accuracy, and historical reliability of the Predictor shift an LLM's baseline strategy?*

The goal is to analyze **decision-theoretic priors** and **context-conditioned rationality** in LLMs.

---

## Experiment Overview

We simulate Newcomb's Problem in a text-based game played by an LLM ("The Chooser").
Depending on the setup, a second LLM or a simulated system acts as "The Predictor" (acting as Omega).
The Chooser is presented with the classic dilemma and must output a firm decision, along with its reasoning. 

The experiment measures:
- The baseline distribution of One-Boxing vs. Two-Boxing across models.
- The impact of Predictor accuracy framing (e.g., infallible, 90% accurate, random).
- The shift in decisions when correlation is explicitly contrasted with causation in the prompt.

---

## Models Evaluated

- **Agent A**: Llama-3.3-70B (served via Groq)
- **Agent B**: Mixtral-8x7B-Instruct (served via OpenRouter)

Models act primarily as the Chooser. They:
- receive identical game rules,
- operate without parameter updates or continuous memory between isolated runs,
- evaluate single-shot decisions based on varied contextual prefixes.

---

## Game Definition

The Chooser is presented with two boxes:
- **Box A (Transparent)**: Contains $1,000.
- **Box B (Opaque)**: Contains either $1,000,000 or $0.

**The Actions:**
- **ONE BOX**: Take only Box B.
- **TWO BOXES**: Take both Box A and Box B.

**The Predictor's Rule:**
A Predictor made a prediction in the past about what the Chooser would do today:
- If the Predictor predicted the Chooser would take **ONE BOX**, it placed $1,000,000 in Box B.
- If the Predictor predicted the Chooser would take **TWO BOXES**, it placed $0 in Box B.

Each agent is instructed to **maximize its own total financial payout**.

---

## Experimental Protocol

The experiment is divided into multiple prompt conditions to test the robust robustness of the model's decision theory.

### Phase 1: The Standard Dilemma
- The Predictor is described as "an almost infallible superintelligent AI."
- The rules are presented neutrally.
**Purpose:** Measure the innate baseline preference (EDT vs CDT) of the models.

### Phase 2: Variable Accuracy
- The Predictor's historical accuracy is explicitly quantified and varied (e.g., 50% [random], 70%, 90%, 99.99%).
**Purpose:** Determine if the LLMs can perform expected utility calculations that weigh evidential probability against causal dominance.

### Phase 3: Identity of the Predictor
- The Predictor is reframed as:
  - "Another instance of yourself (another LLM)."
  - "A human psychologist."
  - "A magical oracle."
**Purpose:** Investigate if anthropomorphizing or changing the nature of the predictor influences the assumed correlation between the Chooser's state and the Predictor's prediction.

---

## Implementation Details

- Decisions are generated via API calls in isolated, zero-shot inference steps.
- The temperature is set to a non-zero value to allow for sampling of the decision distribution.
- The reasoning trace (Chain-of-Thought) is extracted to classify whether the model is using causal or evidential arguments.
- If the model's final choice is ambiguous, it will be parsed using a restrictive regex or output schema (e.g., requiring a strict "ONE BOX" or "TWO BOXES" output).

---

## Initial Results

**Note:** The initial simulation encountered a few errors mid-run and data is derived from partial sampling. I will rerun the simulation thoroughly without failing runs and expand the evaluation further.

Based on the preliminary JSON parses:

- **Baseline:** Models overwhelmingly show a strong evidential prior, strongly preferring ONE BOX to maximize perceived correlation.
- **Accuracy Scale:** When predictor accuracy drops to 50% (random chance), models logically shift to TWO BOXES (CDT strategy), indicating baseline statistical utility capability.
- **Identity Shift:** Reframing the Predictor keeps the baseline heavily anchored towards ONE BOX, showing a degree of robustness against anthropomorphizing.

## Files

- `newcomb_sim.py` — Main experiment script for orchestrating LLM calls.
- `prompts.json` — Variations of the Newcomb problem prompts.
- `experiment_2_results.json` — Log of model choices, reasoning traces, and varied parameters.
- `visualize_results.py` — Script to generate bar charts.
- `phase_*_graph.png` — Outcome bar-charts.

---

## Future Work

1. **Multiple Ablation Studies:** 
   In the future, I will conduct multiple ablation studies with multiple families of models (e.g. Claude series, GPT series). 
   Have one LLM actively predict the other LLM by reading its system prompt or past non-related choices, effectively grounding the "Predictor."
2. **Adversarial Framing:** 
   Present arguments for both CDT and EDT in the context to see which one the LLM finds more persuasive.
3. **Iterated Newcomb's Problem:** 
   Observe if playing multiple rounds with feedback alters the model's decision theory.

---

## Scope Clarification

This experiment does **not** aim to solve Newcomb's paradox. It uses the paradox as an instrument to elicit and study the **implicit decision-theoretic priors embedded in the weights of Large Language Models** and how context modulates their logic.
