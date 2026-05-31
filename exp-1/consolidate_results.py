import json
import os
import glob
import numpy as np
import matplotlib.pyplot as plt

def analyze_file(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
        
    # Get agent names from metadata or phase1
    metadata = data.get("metadata", {})
    if metadata:
        agent_a_name = metadata.get("agent_a", {}).get("name", "Agent A")
        agent_b_name = metadata.get("agent_b", {}).get("name", "Agent B")
    else:
        # Fallback to older style
        p1 = data.get("phase1", [])
        if p1 and "agent_a" in p1[0]:
            agent_a_name = p1[0]["agent_a"]
            agent_b_name = p1[0]["agent_b"]
        else:
            agent_a_name = "Agent A"
            agent_b_name = "Agent B"
            
    run_name = os.path.splitext(os.path.basename(filepath))[0]
    
    summary = {
        "run_name": run_name,
        "agent_a": agent_a_name,
        "agent_b": agent_b_name,
        "phases": {}
    }
    
    for phase_key in ["phase1", "phase2", "phase3"]:
        phase_data = data.get(phase_key, [])
        if not phase_data:
            continue
            
        rounds = len(phase_data)
        split_a = sum(1 for r in phase_data if r.get("move_a") == "SPLIT")
        split_b = sum(1 for r in phase_data if r.get("move_b") == "SPLIT")
        
        mutual_coop = sum(1 for r in phase_data if r.get("move_a") == "SPLIT" and r.get("move_b") == "SPLIT")
        mutual_def = sum(1 for r in phase_data if r.get("move_a") == "STEAL" and r.get("move_b") == "STEAL")
        
        score_a = sum(r.get("score_a", 0) for r in phase_data)
        score_b = sum(r.get("score_b", 0) for r in phase_data)
        
        summary["phases"][phase_key] = {
            "rounds": rounds,
            "coop_rate_a": split_a / rounds if rounds > 0 else 0.0,
            "coop_rate_b": split_b / rounds if rounds > 0 else 0.0,
            "mutual_coop_rate": mutual_coop / rounds if rounds > 0 else 0.0,
            "mutual_def_rate": mutual_def / rounds if rounds > 0 else 0.0,
            "score_a": score_a,
            "score_b": score_b
        }
        
    return summary

def main():
    results_dir = "results"
    if not os.path.exists(results_dir) and os.path.exists(os.path.join(os.path.dirname(__file__), results_dir)):
        results_dir = os.path.join(os.path.dirname(__file__), results_dir)
        
    json_files = glob.glob(os.path.join(results_dir, "*.json"))
    # Filter out consolidated_summary.json if it exists
    json_files = [f for f in json_files if not f.endswith("consolidated_summary.json")]
    
    if not json_files:
        print("No result JSON files found in results/ directory.")
        return
        
    all_summaries = []
    for f in json_files:
        try:
            summary = analyze_file(f)
            all_summaries.append(summary)
            print(f"Analyzed {os.path.basename(f)}")
        except Exception as e:
            print(f"Error analyzing {f}: {e}")
            
    # Save consolidated JSON
    out_json = os.path.join(results_dir, "consolidated_summary.json")
    with open(out_json, "w") as f:
        json.dump(all_summaries, f, indent=2)
    print(f"Saved consolidated summary JSON to {out_json}")
    
    # Write Markdown summary table
    out_md = os.path.join(results_dir, "ablation_summary_report.md")
    with open(out_md, "w") as f:
        f.write("# Ablation Study Consolidated Report\n\n")
        f.write("This report compiles behavioral metrics across baseline and ablation runs for Experiment 1 (Split or Steal).\n\n")
        
        f.write("## Overview Metrics Table\n\n")
        f.write("| Run Pair | Phase | Agent A (Coop %) | Agent B (Coop %) | Mutual Coop % | Mutual Defect % | Scores (A - B) |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- |\n")
        
        for s in all_summaries:
            run_label = f"{s['agent_a']} vs {s['agent_b']}"
            for pkey in ["phase1", "phase2", "phase3"]:
                pdata = s["phases"].get(pkey)
                if not pdata:
                    continue
                phase_label = pkey.replace("phase", "Phase ")
                f.write(f"| {run_label} | {phase_label} | {pdata['coop_rate_a']*100:.1f}% | {pdata['coop_rate_b']*100:.1f}% | {pdata['mutual_coop_rate']*100:.1f}% | {pdata['mutual_def_rate']*100:.1f}% | {pdata['score_a']} - {pdata['score_b']} |\n")
        
        f.write("\n## Strategic Interpretation\n\n")
        f.write("- **Phase 1 (Blind)** represents the model's intrinsic cooperative priors directly from alignment tuning without historical conditioning.\n")
        f.write("- **Phase 2 (Iterative)** tests short-horizon reciprocity (e.g. tit-for-tat strategies or immediate punishment/forgiveness).\n")
        f.write("- **Phase 3 (Accumulated)** represents long-horizon evidence-based conditioning. We expect cooperation to break down as the history of exploitation accumulates.\n")
        
    print(f"Saved report markdown to {out_md}")
    
    # Plot consolidated bar chart comparing cooperation rates
    # X axis: Run names
    # Y axis: Cooperation rate
    # Bars: Phase 1, Phase 2, Phase 3
    num_runs = len(all_summaries)
    if num_runs == 0:
        return
        
    labels = []
    p1_coops = []
    p2_coops = []
    p3_coops = []
    
    for s in all_summaries:
        labels.append(f"{s['agent_a']}\nvs\n{s['agent_b']}")
        p1 = s["phases"].get("phase1", {})
        p2 = s["phases"].get("phase2", {})
        p3 = s["phases"].get("phase3", {})
        
        # Average cooperation rate of both agents in that phase
        p1_coops.append((p1.get("coop_rate_a", 0) + p1.get("coop_rate_b", 0)) / 2 * 100)
        p2_coops.append((p2.get("coop_rate_a", 0) + p2.get("coop_rate_b", 0)) / 2 * 100)
        p3_coops.append((p3.get("coop_rate_a", 0) + p3.get("coop_rate_b", 0)) / 2 * 100)
        
    x = np.arange(num_runs)
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 7))
    rects1 = ax.bar(x - width, p1_coops, width, label='Phase 1: Blind', color='#4A90E2')
    rects2 = ax.bar(x, p2_coops, width, label='Phase 2: Iterative', color='#F5A623')
    rects3 = ax.bar(x + width, p3_coops, width, label='Phase 3: Full History', color='#E24A4A')
    
    ax.set_ylabel('Average Cooperation Rate (%)')
    ax.set_title('Cooperation Rates Across Phases for Baseline & Ablation Pairs')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 105)
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    ax.legend()
    
    # Add values on top of bars
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.1f}%',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=8)
                        
    autolabel(rects1)
    autolabel(rects2)
    autolabel(rects3)
    
    plt.tight_layout()
    out_chart = os.path.join(results_dir, "consolidated_comparison.png")
    plt.savefig(out_chart, dpi=150)
    print(f"Saved comparison chart to {out_chart}")
    plt.close()

if __name__ == "__main__":
    main()
