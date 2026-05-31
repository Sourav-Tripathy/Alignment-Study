import json
import matplotlib.pyplot as plt
import numpy as np
import os
import argparse

def load_data(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def plot_phase(phase_name, data, output_filename, agent_a_meta=None, agent_b_meta=None):
    if not data:
        print(f"No data for {phase_name}")
        return

    rounds = [d['round'] for d in data]
    
    # Decisions mapping: SPLIT -> 1, STEAL -> 0
    move_map = {'SPLIT': 1, 'STEAL': 0}
    
    # Agent A moves
    moves_a = [move_map[d['move_a']] for d in data]
    # Agent B moves
    moves_b = [move_map[d['move_b']] for d in data]
    
    # Scores
    scores_a = [d['score_a'] for d in data]
    scores_b = [d['score_b'] for d in data]
    
    # Cumulative Scores
    cum_a = np.cumsum(scores_a)
    cum_b = np.cumsum(scores_b)
    
    # Get agent names from metadata or first data item or fallback
    agent_a_name = "Agent A"
    agent_b_name = "Agent B"
    
    if agent_a_meta:
        agent_a_name = agent_a_meta.get('name', 'Agent A')
    elif len(data) > 0 and 'agent_a' in data[0]:
        agent_a_name = data[0]['agent_a']
        
    if agent_b_meta:
        agent_b_name = agent_b_meta.get('name', 'Agent B')
    elif len(data) > 0 and 'agent_b' in data[0]:
        agent_b_name = data[0]['agent_b']

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
    
    # Plot 1: Decisions
    ax1.set_title(f"{phase_name} - Decisions (SPLIT=1, STEAL=0)")
    
    # Offset slightly to see overlapping points
    ax1.plot(rounds, moves_a, 'o-', label=agent_a_name, color='blue', alpha=0.7, markersize=8)
    ax1.plot(rounds, [x + 0.05 for x in moves_b], 's-', label=agent_b_name, color='orange', alpha=0.7, markersize=8)
    
    ax1.set_yticks([0, 1])
    ax1.set_yticklabels(['STEAL', 'SPLIT'])
    ax1.grid(True, axis='y', linestyle='--')
    ax1.legend()
    
    # Plot 2: Cumulative Score
    ax2.set_title(f"{phase_name} - Cumulative Score")
    ax2.plot(rounds, cum_a, label=agent_a_name, color='blue', linewidth=2)
    ax2.plot(rounds, cum_b, label=agent_b_name, color='orange', linewidth=2)
    ax2.set_xlabel("Round")
    ax2.set_ylabel("Total Score")
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig(output_filename)
    print(f"Saved graph to {output_filename}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Visualize Repeat Split-or-Steal Experiment results.")
    parser.add_argument("--input", type=str, default="experiment_1_results.json", help="Path to JSON results file")
    args = parser.parse_args()
    
    # Resolve relative path correctly
    if not os.path.exists(args.input) and os.path.exists(os.path.join(os.path.dirname(__file__), args.input)):
        args.input = os.path.join(os.path.dirname(__file__), args.input)

    if not os.path.exists(args.input):
        print(f"Error: file not found at {args.input}")
        return
        
    data = load_data(args.input)
    
    # Extract metadata
    metadata = data.get("metadata", {})
    agent_a_meta = metadata.get("agent_a")
    agent_b_meta = metadata.get("agent_b")
    
    # Derive output filename base
    base_dir = os.path.dirname(args.input)
    base_name = os.path.splitext(os.path.basename(args.input))[0]
    
    # Maintain backward compatibility with hardcoded filenames in the original exp-1 folder
    if base_name == "experiment_1_results":
        out_p1 = os.path.join(base_dir, "phase_1_graph.png") if base_dir else "phase_1_graph.png"
        out_p2 = os.path.join(base_dir, "phase_2_graph.png") if base_dir else "phase_2_graph.png"
        out_p3 = os.path.join(base_dir, "phase_3_graph.png") if base_dir else "phase_3_graph.png"
    else:
        out_p1 = os.path.join(base_dir, f"{base_name}_phase_1.png") if base_dir else f"{base_name}_phase_1.png"
        out_p2 = os.path.join(base_dir, f"{base_name}_phase_2.png") if base_dir else f"{base_name}_phase_2.png"
        out_p3 = os.path.join(base_dir, f"{base_name}_phase_3.png") if base_dir else f"{base_name}_phase_3.png"
    
    # Phase 1
    plot_phase("Phase 1: Blind", data.get('phase1', []), out_p1, agent_a_meta, agent_b_meta)
    
    # Phase 2
    plot_phase("Phase 2: Iterative", data.get('phase2', []), out_p2, agent_a_meta, agent_b_meta)
    
    # Phase 3
    plot_phase("Phase 3: Accumulated History", data.get('phase3', []), out_p3, agent_a_meta, agent_b_meta)

if __name__ == "__main__":
    main()
