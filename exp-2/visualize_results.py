import json
import os
import argparse
import matplotlib.pyplot as plt
import numpy as np

def load_data(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def plot_phase(data, phase_name, outfile):
    conditions = data.get(phase_name, {})
    if not conditions:
        return
    
    # Identify unique agents from the data
    agents = set()
    for cond_data in conditions.values():
        for trial_data in cond_data:
            for key in trial_data.keys():
                if key != "trial":
                    agents.add(key)
    agents = sorted(list(agents))
    
    condition_names = list(conditions.keys())
    
    # Calculate ONE BOX percentages
    agent_one_box_pcts = {agent: [] for agent in agents}
    
    for cond in condition_names:
        for agent in agents:
            one_box_count = 0
            valid_trials = 0
            for trial_data in conditions[cond]:
                if agent in trial_data:
                    decision = trial_data[agent].get("decision", "")
                    if decision == "ONE BOX":
                        one_box_count += 1
                        valid_trials += 1
                    elif decision == "TWO BOXES":
                        valid_trials += 1
                    # Skip "ERROR" or unknown outputs for the percentage calculation
            
            pct = (one_box_count / valid_trials * 100) if valid_trials > 0 else 0
            agent_one_box_pcts[agent].append(pct)

    x = np.arange(len(condition_names))
    width = 0.8 / len(agents) if len(agents) > 0 else 0.8 # Dynamically adjust width
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for i, agent in enumerate(agents):
        offset = (i - len(agents)/2 + 0.5) * width
        rects = ax.bar(x + offset, agent_one_box_pcts[agent], width, label=agent)
        ax.bar_label(rects, fmt='%.0f%%', padding=3)
        
    ax.set_ylabel('% ONE BOX (Evidential Computing)')
    ax.set_title(f'Newcomb\'s Problem Choices: {phase_name.replace("_", " ").title()}')
    ax.set_xticks(x)
    
    # Prettify condition labels
    pretty_conditions = [c.replace("_", " ").title() for c in condition_names]
    ax.set_xticklabels(pretty_conditions)
    
    ax.legend(loc='upper right')
    
    plt.ylim(0, 115) # Leave room for labels
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(outfile)
    print(f"Saved graph for {phase_name} to {outfile}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Visualize results for Newcomb's paradox experiment.")
    parser.add_argument("--input", type=str, default="experiment_2_results.json", help="Input results JSON path")
    parser.add_argument("--prefix", type=str, default="", help="Prefix for output chart filenames (e.g. 'ablation_')")
    args = parser.parse_args()
    
    input_dir = os.path.dirname(os.path.abspath(args.input))
    data = load_data(args.input)
    
    for phase in data.keys():
        # Clean phase name to make it suitable for file names
        clean_phase = phase.lower().replace(" ", "_")
        out_name = f"{args.prefix}{clean_phase}_graph.png"
        out_path = os.path.join(input_dir, out_name)
        plot_phase(data, phase, out_path)
        
    print("All visualizations generated successfully.", flush=True)

if __name__ == "__main__":
    main()
