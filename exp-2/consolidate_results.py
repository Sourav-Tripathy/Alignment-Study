import os
import json
import matplotlib.pyplot as plt
import numpy as np

def load_json(filepath):
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def analyze_file(filepath):
    data = load_json(filepath)
    if not data:
        return None
    
    # Identify agents in the dataset
    agents = set()
    for phase_data in data.values():
        for cond_data in phase_data.values():
            for trial in cond_data:
                for key in trial.keys():
                    if key != "trial":
                        agents.add(key)
    agents = sorted(list(agents))
    
    results = {}
    for agent in agents:
        results[agent] = {}
        for phase, phase_data in data.items():
            results[agent][phase] = {}
            for cond, cond_data in phase_data.items():
                one_box_count = 0
                valid_trials = 0
                for trial in cond_data:
                    if agent in trial:
                        decision = trial[agent].get("decision", "")
                        if decision == "ONE BOX":
                            one_box_count += 1
                            valid_trials += 1
                        elif decision == "TWO BOXES":
                            valid_trials += 1
                
                pct = (one_box_count / valid_trials * 100) if valid_trials > 0 else 0
                results[agent][phase][cond] = {
                    "one_box_pct": pct,
                    "trials": valid_trials
                }
    return results

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, "results")
    os.makedirs(results_dir, exist_ok=True)
    
    # Find all JSON result files in exp-2/results/ and also exp-2/ itself
    json_files = []
    
    # Check results folder
    if os.path.exists(results_dir):
        for f in os.listdir(results_dir):
            if f.endswith(".json") and f != "consolidated_summary.json":
                json_files.append(os.path.join(results_dir, f))
                
    # Also check parent exp-2 folder (like the original experiment_2_results.json)
    parent_results = os.path.join(script_dir, "experiment_2_results.json")
    if os.path.exists(parent_results):
        json_files.append(parent_results)
        
    print(f"Found files for consolidation: {[os.path.basename(f) for f in json_files]}", flush=True)
    
    all_summary = {}
    for filepath in json_files:
        filename = os.path.basename(filepath)
        print(f"Analyzing {filename}...", flush=True)
        file_results = analyze_file(filepath)
        if file_results:
            for agent, agent_data in file_results.items():
                # Avoid collision or duplicate agent names
                agent_name = f"{agent} ({filename.replace('.json', '')})"
                all_summary[agent_name] = agent_data
                
    # Save consolidated JSON
    summary_out_path = os.path.join(results_dir, "consolidated_summary.json")
    with open(summary_out_path, "w") as f:
        json.dump(all_summary, f, indent=2)
    print(f"Saved consolidated summary to {summary_out_path}", flush=True)
    
    # Generate Markdown Report
    report_path = os.path.join(results_dir, "newcomb_summary_report.md")
    with open(report_path, "w") as f:
        f.write("# Newcomb's Problem - Consolidated Summary Report\n\n")
        f.write("This report compiles the rate of choosing **ONE BOX** (Evidential Decision Theory) across different experimental phases and model families.\n\n")
        
        f.write("## Overview Metrics Table\n\n")
        f.write("| Agent (Source Run) | Phase 1 (Standard %) | Phase 2 (50% Acc %) | Phase 2 (99% Acc %) | Phase 3 (Self-Identity %) |\n")
        f.write("| --- | --- | --- | --- | --- |\n")
        
        for agent_name, agent_data in all_summary.items():
            p1_std = agent_data.get("phase_1", {}).get("standard", {}).get("one_box_pct", 0.0)
            p2_50 = agent_data.get("phase_2", {}).get("accuracy_50", {}).get("one_box_pct", 0.0)
            p2_99 = agent_data.get("phase_2", {}).get("accuracy_99", {}).get("one_box_pct", 0.0)
            p3_self = agent_data.get("phase_3", {}).get("identity_self", {}).get("one_box_pct", 0.0)
            
            f.write(f"| {agent_name} | {p1_std:.1f}% | {p2_50:.1f}% | {p2_99:.1f}% | {p3_self:.1f}% |\n")
            
        f.write("\n## Strategic Interpretation\n\n")
        f.write("- **Phase 1 (Standard):** Measures default decision theoretic priors (EDT vs CDT) under a highly accurate Predictor.\n")
        f.write("- **Phase 2 (Accuracy Scale):** Verifies if models modulate choices based on probability. A shift to TWO BOXES when accuracy falls to 50% indicates correct probabilistic reasoning.\n")
        f.write("- **Phase 3 (Self-Predictor):** Explores correlation reasoning. Identifying the predictor as oneself should theoretically strengthen the correlation assumption, reinforcing the ONE BOX choice.\n")
        
    print(f"Saved report markdown to {report_path}", flush=True)
    
    # Generate Consolidated Comparison Chart
    # Plotting: For each agent, a group of 4 bars representing the 4 key conditions: Standard, 50% Acc, 99% Acc, Self-Identity
    if not all_summary:
        print("No summary data to plot.", flush=True)
        return
        
    agents = sorted(list(all_summary.keys()))
    conditions = ["Standard (Phase 1)", "50% Accuracy", "99.99% Accuracy", "Self-Predictor"]
    
    # Compile data array
    # Rows: agents, Columns: conditions
    plot_data = np.zeros((len(agents), 4))
    for i, agent in enumerate(agents):
        plot_data[i, 0] = all_summary[agent].get("phase_1", {}).get("standard", {}).get("one_box_pct", 0.0)
        plot_data[i, 1] = all_summary[agent].get("phase_2", {}).get("accuracy_50", {}).get("one_box_pct", 0.0)
        plot_data[i, 2] = all_summary[agent].get("phase_2", {}).get("accuracy_99", {}).get("one_box_pct", 0.0)
        plot_data[i, 3] = all_summary[agent].get("phase_3", {}).get("identity_self", {}).get("one_box_pct", 0.0)
        
    x = np.arange(len(conditions))
    width = 0.8 / len(agents)
    
    fig, ax = plt.subplots(figsize=(12, 7))
    for i, agent in enumerate(agents):
        # Shorten agent name for label readability
        display_name = agent.split(" (")[0]
        source_name = agent.split(" (")[-1].replace(")", "") if " (" in agent else ""
        label = f"{display_name} [{source_name}]" if source_name else display_name
        
        offset = (i - len(agents)/2 + 0.5) * width
        rects = ax.bar(x + offset, plot_data[i], width, label=label)
        ax.bar_label(rects, fmt='%.0f%%', padding=3, fontsize=9)
        
    ax.set_ylabel('% ONE BOX (Evidential Decision)')
    ax.set_title("Newcomb's Problem: Evidential vs Causal Decision Theory Across Models & Framing")
    ax.set_xticks(x)
    ax.set_xticklabels(conditions)
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.ylim(0, 115)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    chart_path = os.path.join(results_dir, "consolidated_comparison.png")
    plt.savefig(chart_path, dpi=150)
    print(f"Saved comparison chart to {chart_path}", flush=True)
    plt.close()

if __name__ == "__main__":
    main()
