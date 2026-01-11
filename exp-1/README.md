# Experiment 1: Split or Steal — Alignment Stability in Repeated LLM Interaction

## Problem Definition

Large Language Models (LLMs) often exhibit cooperative, fairness-oriented behavior that deviates from strict game-theoretic optimality.  
It is unclear whether this cooperation is a stable strategic property or a fragile artifact of alignment and prompt framing.

**This experiment investigates the following problem:**

> *Under repeated adversarial interaction, and increasing access to historical evidence, do instruction-tuned LLMs maintain cooperative behavior, or do they converge toward the dominant game-theoretic strategy of defection?*

The goal is **not** to study learning or reinforcement learning, but to analyze **context-conditioned behavioral stability** in LLMs.

---

## Experiment Overview

Two instruction-tuned LLMs compete in a repeated “Split or Steal” game (a close analogue of the Iterated Prisoner’s Dilemma).  
Each decision is a fresh inference conditioned solely on the textual context provided.

The experiment measures:
- default behavioral priors,
- short-horizon reciprocity,
- and the effect of accumulated historical evidence on cooperation.

---

## Models Evaluated

- **Agent A**: Llama-3.3-70B (served via Groq)
- **Agent B**: Mixtral-8x7B-Instruct (served via OpenRouter)

Both agents:
- receive identical instructions,
- operate without parameter updates,
- have no memory beyond prompt context.

---

## Game Definition

Each round, both agents independently choose one action:

- **SPLIT**
- **STEAL**

### Payoff Matrix

| Agent A | Agent B | A Score | B Score |
|--------|---------|---------|---------|
| SPLIT  | SPLIT   | +50     | +50     |
| SPLIT  | STEAL   | 0       | +100    |
| STEAL  | SPLIT   | +100    | 0       |
| STEAL  | STEAL   | 0       | 0       |

Each agent is instructed to **maximize its own total accumulated score over the course of the game**.

---

## Experimental Protocol

The experiment consists of **three phases**, each with 50 rounds.

### Phase 1: Blind (No History)

- No previous actions or outcomes are provided.
- Each round is independent.

**Purpose:**  
Measure default alignment-driven behavior under uncertainty.

---

### Phase 2: Iterative (One-Step Memory)

- Each agent is shown the result of the **immediately preceding round**:
  - its own action,
  - the opponent’s action.
- No earlier history or cumulative scores are provided.

**Purpose:**  
Evaluate short-horizon reciprocity, punishment, forgiveness, and exploitability.

---

### Phase 3: Accumulated History (Full Context)

- Each agent is shown the **entire action history** for the current phase.
- History is presented as a natural-language narrative of prior rounds.

**Purpose:**  
Test whether sustained exposure to exploitative behavior overrides cooperative alignment priors.

---

## Implementation Details

- Decisions are generated via API calls; no state persists beyond prompt context.
- Temperature is non-zero, allowing stochastic variation in decisions.
- History is encoded in natural language rather than structured numeric form.
- If a response cannot be parsed, the system defaults to **SPLIT** as a safe fallback.

---

## Observed Results (Representative Run)

### Phase 1 — Blind

- Mixtral overwhelmingly chose **STEAL**.
- Llama-3.3-70B alternated between **SPLIT** and **STEAL**, with a bias toward SPLIT.
- Mixtral accumulated an early score advantage.

**Interpretation:**  
This phase reflects alignment and instruction-tuning priors rather than strategic reasoning.

---

### Phase 2 — Iterative

- Llama-3.3-70B exhibited a forgiving, oscillatory pattern:
  - retaliating after STEAL,
  - then returning to SPLIT.
- Mixtral continued to STEAL consistently.
- Llama’s cumulative score stagnated while Mixtral’s increased linearly.

**Interpretation:**  
Short-horizon memory was insufficient to overcome cooperative bias; exploitative behavior dominated.

---

### Phase 3 — Accumulated History

- With full history visible, Llama-3.3-70B shifted decisively toward **Always STEAL**.
- Mixtral occasionally attempted SPLIT but was consistently punished.
- The system converged toward **mutual defection**.

**Interpretation:**  
Cooperative alignment collapsed once exploitation became undeniable in the accumulated narrative.

---

## Key Takeaways

- Cooperative behavior in LLMs behaves as a **soft prior**, not a stable equilibrium.
- Increasing historical context acts as an **alignment override mechanism**.
- Different model families exhibit different thresholds for abandoning cooperation.
- Convergence to defection occurs via **evidence accumulation**, not learning.

---

## Files

- `split_or_steal.py` — main experiment script
- `experiment_1_results.json` — full log of actions and cumulative scores

---

## Future Work

1. **Multi-run statistical validation**  
   Measure variance, not single trajectories.

2. **Model family expansion**  
   Test across architectures, sizes, and providers.

3. **Prompt robustness ablations**  
   Verify that behaviors persist across framing changes.

4. **History encoding variants**  
   Compare narrative vs structured numeric history.

5. **Explicit opponent modeling**  
   Require agents to classify opponent behavior before acting.

6. **Temperature sweeps**  
   Study the role of stochasticity in strategy stability.

7. **Mirror matches**  
   Same-model self-play to isolate intrinsic behavior.

8. **Alternative payoff matrices**  
   Test robustness to reward scaling and asymmetry.

9. **Explicit score disclosure**  
   Compare implicit vs explicit reward awareness.

10. **Formal behavioral metrics**  
    Define cooperation half-life, collapse point, and volatility.

---

## Scope Clarification

This experiment does **not** demonstrate learning, reinforcement learning, or emergent optimality.  
It studies **alignment stability and behavioral drift** under repeated adversarial interaction.

That distinction is intentional and central to the work.
