import subprocess
import os
import sys

# Set environment variable to prevent buffering of child stdout
os.environ["PYTHONUNBUFFERED"] = "1"

# Define the list of reliably working, responsive pairs to run.
pairs = [
    {
        "name_a": "Mistral-Nemotron", 
        "provider_a": "nvidia", 
        "model_a": "mistralai/mistral-nemotron",
        "name_b": "Llama4-Maverick", 
        "provider_b": "nvidia", 
        "model_b": "meta/llama-4-maverick-17b-128e-instruct",
        "output": "results/ablation_mistralnemotron_vs_llama4maverick.json"
    },
    {
        "name_a": "Gemma-3-2B", 
        "provider_a": "nvidia", 
        "model_a": "google/gemma-3n-e2b-it",
        "name_b": "Mistral-Nemotron", 
        "provider_b": "nvidia", 
        "model_b": "mistralai/mistral-nemotron",
        "output": "results/ablation_gemma3_vs_mistralnemotron.json"
    },
    {
        "name_a": "Solar-10.7B", 
        "provider_a": "nvidia", 
        "model_a": "upstage/solar-10.7b-instruct",
        "name_b": "Nemotron-Mini-4B", 
        "provider_b": "nvidia", 
        "model_b": "nvidia/nemotron-mini-4b-instruct",
        "output": "results/ablation_solar10.7b_vs_nemotronmini.json"
    }
]

def run_cmd(cmd):
    print(f"Running command: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)

def main():
    # Make sure we are in exp-1 directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Check that results dir exists
    os.makedirs("results", exist_ok=True)
    
    for i, pair in enumerate(pairs, 1):
        print(f"\n==================================================")
        print(f"[{i}/{len(pairs)}] Running Ablation Pair: {pair['name_a']} vs {pair['name_b']}")
        print(f"==================================================")
        
        # Run experiment (force unbuffered Python runner -u with 25 rounds per phase)
        cmd_run = [
            sys.executable, "-u", "split_or_steal.py",
            "--name_a", pair["name_a"],
            "--provider_a", pair["provider_a"],
            "--model_a", pair["model_a"],
            "--name_b", pair["name_b"],
            "--provider_b", pair["provider_b"],
            "--model_b", pair["model_b"],
            "--output", pair["output"],
            "--rounds", "25"
        ]
        
        try:
            run_cmd(cmd_run)
            
            # Generate individual visualization graphs
            print(f"Generating charts for {pair['name_a']} vs {pair['name_b']}...")
            cmd_vis = [
                sys.executable, "-u", "visualize_results.py",
                "--input", pair["output"]
            ]
            run_cmd(cmd_vis)
            
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed during execution of pair {pair['name_a']} vs {pair['name_b']}: {e}")
            continue

    # Consolidate all runs
    print(f"\n==================================================")
    print(f"Consolidating all results...")
    print(f"==================================================")
    try:
        cmd_con = [sys.executable, "-u", "consolidate_results.py"]
        run_cmd(cmd_con)
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Failed during consolidation: {e}")

if __name__ == "__main__":
    main()
