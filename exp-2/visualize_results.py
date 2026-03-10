import json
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
    width = 0.8 / len(agents)  # Dynamically adjust width based on number of agents
    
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

if __name__ == "__main__":
    data = load_data("experiment_2_results.json")
    for phase in data.keys():
        plot_phase(data, phase, f"{phase}_graph.png")
    print("All visualizations generated successfully.")
