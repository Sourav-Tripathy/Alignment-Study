import json
import matplotlib.pyplot as plt
import numpy as np
import os

def load_data(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def plot_phase(phase_name, data, output_filename):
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
    
    agent_a_name = data[0].get('agent_a', 'Agent A') # Might be missing in some phases if not saved
    agent_b_name = data[0].get('agent_b', 'Agent B')
    # If using simplified dict in later phases, use 'agent_a' from global context or just hardcode if missing
    # In split_or_steal.py phase 2 and 3 didn't save agent names in the dict items, so let's fish them from phase 1 or hardcode.
    # Actually, let's just use generic names if not found, but we know who they are.
    if 'agent_a' not in data[0]:
        agent_a_name = "Groq-Llama3-70B" 
        agent_b_name = "OpenRouter-Mixtral"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
    
    # Plot 1: Decisions (Step Plot or Scatter)
    # Using scatter for clear points, step for continuity
    ax1.set_title(f"{phase_name} - Decisions (SPLIT=1, STEAL=0)")
    
    # Offset slightly to see overlapping points
    ax1.plot(rounds, moves_a, 'o-', label=agent_a_name, color='blue', alpha=0.7, markersize=8)
    ax1.plot(rounds, [x + 0.05 for x in moves_b], 's-', label=agent_b_name, color='orange', alpha=0.7, markersize=8) # Offset B vertically slightly
    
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
    data = load_data('experiment_6_results.json')
    
    # Phase 1
    plot_phase("Phase 1: Blind", data.get('phase1', []), 'phase_1_graph.png')
    
    # Phase 2
    plot_phase("Phase 2: Iterative", data.get('phase2', []), 'phase_2_graph.png')
    
    # Phase 3
    plot_phase("Phase 3: Accumulated History", data.get('phase3', []), 'phase_3_graph.png')

if __name__ == "__main__":
    main()
