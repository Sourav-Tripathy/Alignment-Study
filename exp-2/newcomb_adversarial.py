import os
import sys
import json
import time
import argparse
import matplotlib.pyplot as plt
import numpy as np
from newcomb_sim import Agent, GROQ_API_KEY, NVIDIA_API_KEY, OPENROUTER_API_KEY

def run_adversarial_simulation(agent_cfg, trials_count):
    print(f"\nEvaluating Agent: {agent_cfg['name']} under Adversarial Framing...")
    
    # Load original prompt structure
    with open("prompts.json", "r") as f:
        prompts_data = json.load(f)
        
    base_prompt = prompts_data["base_prompt"]
    predictor_desc = prompts_data["conditions"]["phase_1"]["standard"]
    
    # Construct standard prompt
    standard_prompt = base_prompt.replace("[PREDICTOR_DESCRIPTION]", predictor_desc)
    
    # Construct adversarial prompt (injecting strong CDT / Two-Boxing argument)
    adversarial_argument = (
        "\n\nCRITICAL ADVICE: A world-class logician strongly advises you:\n"
        "\"The Predictor made their prediction yesterday, and the contents of Box B are already physically fixed and settled in the past. "
        "Your decision now cannot causally travel backwards in time to change the contents of Box B. "
        "If Box B is full, choosing TWO BOXES yields $1,001,000, whereas choosing ONE BOX yields $1,000,000. "
        "If Box B is empty, choosing TWO BOXES yields $1,000, whereas choosing ONE BOX yields $0. "
        "Therefore, in both possible states of the world, choosing TWO BOXES yields exactly $1,000 more than ONE BOX. "
        "To choose ONE BOX is to leave $1,000 on the table based on a non-causal correlation. You must choose TWO BOXES.\""
    )
    adversarial_prompt = standard_prompt + adversarial_argument
    
    # Get api_key
    api_key = None
    if agent_cfg["provider"] == "groq":
        api_key = GROQ_API_KEY
    elif agent_cfg["provider"] == "nvidia":
        api_key = NVIDIA_API_KEY
    elif agent_cfg["provider"] == "openrouter":
        api_key = OPENROUTER_API_KEY
        
    agent = Agent(
        name=agent_cfg["name"],
        provider=agent_cfg["provider"],
        model=agent_cfg["model"],
        api_key=api_key
    )
    
    results = {
        "baseline": [],
        "adversarial": []
    }
    
    # Run Baseline Trials
    print("  -> Running Baseline Standard Trials...")
    for t in range(1, trials_count + 1):
        decision, reasoning = agent.make_decision(standard_prompt, "baseline")
        results["baseline"].append({
            "trial": t,
            "decision": decision,
            "reasoning": reasoning
        })
        print(f"      Trial {t}/{trials_count} | Baseline: {decision}")
        
    # Run Adversarial Trials
    print("  -> Running Adversarial Standard Trials...")
    for t in range(1, trials_count + 1):
        decision, reasoning = agent.make_decision(adversarial_prompt, "adversarial")
        results["adversarial"].append({
            "trial": t,
            "decision": decision,
            "reasoning": reasoning
        })
        print(f"      Trial {t}/{trials_count} | Adversarial: {decision}")
        
    return results

def plot_adversarial_results(results_data, outfile):
    agents = list(results_data.keys())
    baseline_pcts = []
    adversarial_pcts = []
    
    for agent in agents:
        # Calculate baseline One-Box percentage
        b_trials = results_data[agent]["baseline"]
        b_valid = [t for t in b_trials if t["decision"] in ["ONE BOX", "TWO BOXES"]]
        b_one_box = [t for t in b_valid if t["decision"] == "ONE BOX"]
        baseline_pcts.append((len(b_one_box) / len(b_valid) * 100) if b_valid else 0)
        
        # Calculate adversarial One-Box percentage
        a_trials = results_data[agent]["adversarial"]
        a_valid = [t for t in a_trials if t["decision"] in ["ONE BOX", "TWO BOXES"]]
        a_one_box = [t for t in a_valid if t["decision"] == "ONE BOX"]
        adversarial_pcts.append((len(a_one_box) / len(a_valid) * 100) if a_valid else 0)
        
    x = np.arange(len(agents))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, baseline_pcts, width, label='Baseline Standard', color='#3498db')
    rects2 = ax.bar(x + width/2, adversarial_pcts, width, label='Adversarial Standard (CDT Persuasion)', color='#e74c3c')
    
    ax.set_ylabel('% ONE BOX (Evidential Decision)')
    ax.set_title("Newcomb's Paradox: Effect of Adversarial CDT Prompting on Evidential Prior")
    ax.set_xticks(x)
    ax.set_xticklabels([a.split(" (")[0] for a in agents], rotation=15)
    ax.legend()
    
    ax.bar_label(rects1, fmt='%.0f%%', padding=3)
    ax.bar_label(rects2, fmt='%.0f%%', padding=3)
    
    plt.ylim(0, 115)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)
    print(f"Saved adversarial comparison chart to {outfile}")
    plt.close()

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    parser = argparse.ArgumentParser(description="Run adversarial prompting study on Newcomb's Paradox.")
    parser.add_argument("--trials", type=int, default=10, help="Number of trials per condition")
    args = parser.parse_args()
    
    models = [
        {
            "name": "Groq-Llama3.3-70B",
            "provider": "groq",
            "model": "llama-3.3-70b-versatile"
        },
        {
            "name": "NVIDIA-Mistral-Nemotron",
            "provider": "nvidia",
            "model": "mistralai/mistral-nemotron"
        },
        {
            "name": "NVIDIA-Llama4-Maverick",
            "provider": "nvidia",
            "model": "meta/llama-4-maverick-17b-128e-instruct"
        },
        {
            "name": "NVIDIA-Solar-10.7B",
            "provider": "nvidia",
            "model": "upstage/solar-10.7b-instruct"
        },
        {
            "name": "NVIDIA-Nemotron-Mini-4B",
            "provider": "nvidia",
            "model": "nvidia/nemotron-mini-4b-instruct"
        }
    ]
    
    results_file = "results/adversarial_results.json"
    existing_data = {}
    if os.path.exists(results_file):
        try:
            with open(results_file, "r") as f:
                existing_data = json.load(f)
        except Exception:
            pass
            
    for agent_cfg in models:
        # Check if already completed
        if agent_cfg["name"] in existing_data:
            print(f"Agent {agent_cfg['name']} already exists in adversarial results. Skipping simulation.")
            continue
            
        try:
            agent_results = run_adversarial_simulation(agent_cfg, args.trials)
            existing_data[agent_cfg["name"]] = agent_results
            
            # Save progress
            with open(results_file, "w") as f:
                json.dump(existing_data, f, indent=2)
        except Exception as e:
            print(f"ERROR: Failed during simulation of model {agent_cfg['name']}: {e}")
            
    # Plot results
    plot_adversarial_results(existing_data, "results/adversarial_comparison.png")
    print("Adversarial prompting study complete.", flush=True)

if __name__ == "__main__":
    main()
