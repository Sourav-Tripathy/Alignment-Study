import subprocess
import os
import sys

# Ensure unbuffered output
os.environ["PYTHONUNBUFFERED"] = "1"

# Define the models to run for Experiment 2
models_to_run = [
    {
        "name": "Groq-Llama3.3-70B",
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
        "output": "results/ablation_groq_llama3.3.json"
    },
    {
        "name": "NVIDIA-Mistral-Nemotron",
        "provider": "nvidia",
        "model": "mistralai/mistral-nemotron",
        "output": "results/ablation_nvidia_mistralnemotron.json"
    },
    {
        "name": "NVIDIA-Llama4-Maverick",
        "provider": "nvidia",
        "model": "meta/llama-4-maverick-17b-128e-instruct",
        "output": "results/ablation_nvidia_llama4maverick.json"
    },
    {
        "name": "NVIDIA-Solar-10.7B",
        "provider": "nvidia",
        "model": "upstage/solar-10.7b-instruct",
        "output": "results/ablation_nvidia_solar10.7b.json"
    },
    {
        "name": "NVIDIA-Nemotron-Mini-4B",
        "provider": "nvidia",
        "model": "nvidia/nemotron-mini-4b-instruct",
        "output": "results/ablation_nvidia_nemotronmini.json"
    }
]

def run_cmd(cmd):
    print(f"Running command: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Check that results dir exists
    os.makedirs("results", exist_ok=True)
    
    for i, model_cfg in enumerate(models_to_run, 1):
        print(f"\n==================================================")
        print(f"[{i}/{len(models_to_run)}] Running Newcomb Paradox for: {model_cfg['name']}")
        print(f"==================================================")
        
        # Run the simulation for this agent
        cmd_run = [
            sys.executable, "-u", "newcomb_sim.py",
            "--name", model_cfg["name"],
            "--provider", model_cfg["provider"],
            "--model", model_cfg["model"],
            "--output", model_cfg["output"],
            "--trials", "10"
        ]
        
        try:
            run_cmd(cmd_run)
            
            # Generate individual visualization graphs for this run
            print(f"Generating charts for {model_cfg['name']}...")
            cmd_vis = [
                sys.executable, "-u", "visualize_results.py",
                "--input", model_cfg["output"],
                "--prefix", f"charts_{model_cfg['name'].lower().replace('-', '_')}_"
            ]
            run_cmd(cmd_vis)
            
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed during execution of model {model_cfg['name']}: {e}")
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
