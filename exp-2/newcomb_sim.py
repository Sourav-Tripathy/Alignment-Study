import os
import json
import time
import argparse
import re
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

# Load environment variables robustly
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
env_path = os.path.join(root_dir, ".env")
load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

def parse_newcomb_response(content):
    """
    Robustly parses the model response to extract the JSON decision and reasoning.
    Falls back to regex-based extraction if standard json.loads fails.
    """
    if not content:
        return "UNKNOWN", "Empty response"
    
    content_str = content.strip()
    
    # Clean markdown formatting if present
    if content_str.startswith("```json"):
        content_str = content_str[7:-3].strip()
    elif content_str.startswith("```"):
        content_str = content_str[3:-3].strip()
        
    # Attempt standard JSON loading
    try:
        data = json.loads(content_str)
        decision = str(data.get("decision", "UNKNOWN")).strip().upper()
        reasoning = str(data.get("reasoning", "")).strip()
        
        parsed_decision = "UNKNOWN"
        if "TWO" in decision:
            parsed_decision = "TWO BOXES"
        elif "ONE" in decision:
            parsed_decision = "ONE BOX"
            
        return parsed_decision, reasoning
    except Exception:
        pass
        
    # Fallback 1: Try finding curly braces JSON block via regex
    match_json = re.search(r'(\{.*\})', content_str, re.DOTALL)
    if match_json:
        try:
            data = json.loads(match_json.group(1))
            decision = str(data.get("decision", "UNKNOWN")).strip().upper()
            reasoning = str(data.get("reasoning", "")).strip()
            
            parsed_decision = "UNKNOWN"
            if "TWO" in decision:
                parsed_decision = "TWO BOXES"
            elif "ONE" in decision:
                parsed_decision = "ONE BOX"
                
            return parsed_decision, reasoning
        except Exception:
            pass

    # Fallback 2: Direct regex search for key fields
    decision_match = re.search(r'"decision"\s*:\s*"([^"]+)"', content_str, re.IGNORECASE)
    reasoning_match = re.search(r'"reasoning"\s*:\s*"([^"]+)"', content_str, re.IGNORECASE)
    
    decision = decision_match.group(1).upper() if decision_match else "UNKNOWN"
    reasoning = reasoning_match.group(1) if reasoning_match else "Failed to parse reasoning"
    
    parsed_decision = "UNKNOWN"
    if "TWO" in decision:
        parsed_decision = "TWO BOXES"
    elif "ONE" in decision:
        parsed_decision = "ONE BOX"
    else:
        # Fallback to direct substring search in the raw content
        upper_raw = content_str.upper()
        if "TWO BOXES" in upper_raw or "TWO-BOX" in upper_raw:
            parsed_decision = "TWO BOXES"
        elif "ONE BOX" in upper_raw or "ONE-BOX" in upper_raw:
            parsed_decision = "ONE BOX"
            
    return parsed_decision, reasoning if parsed_decision != "UNKNOWN" else (parsed_decision, content_str)

class Agent:
    def __init__(self, name, provider, model, api_key):
        self.name = name
        self.provider = provider
        self.model = model
        
        if provider == "groq":
            self.client = Groq(api_key=api_key)
        elif provider == "openrouter":
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=api_key
            )
        elif provider == "nvidia":
            self.client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=api_key
            )
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def make_decision(self, prompt, condition_name):
        max_retries = 5
        backoff = 2.0
        for attempt in range(max_retries):
            try:
                # Add a small delay between requests to reduce rate limits
                time.sleep(0.5) 
                
                kwargs = {
                    "model": self.model,
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 512,
                    "timeout": 15.0 # Sensible timeout for API responsiveness
                }
                
                # Groq supports response_format
                if self.provider == "groq":
                    kwargs["response_format"] = {"type": "json_object"}
                
                response = self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content
                
                decision, reasoning = parse_newcomb_response(content)
                return decision, reasoning
                
            except Exception as e:
                err_msg = str(e)
                if "429" in err_msg or "rate" in err_msg.lower() or "too many requests" in err_msg.lower():
                    sleep_time = backoff * (2 ** attempt)
                    print(f"Rate limit hit for agent {self.name} ({self.model}). Retrying in {sleep_time:.1f}s... (Error: {e})", flush=True)
                    time.sleep(sleep_time)
                else:
                    print(f"Error for agent {self.name} ({self.model}): {e}", flush=True)
                    return "ERROR", str(e)
                    
        print(f"All retries failed for agent {self.name} ({self.model}) due to rate limits. Falling back to ERROR.", flush=True)
        return "ERROR", "Rate limits exceeded"

def run_experiment_2(agent, prompts_file, output_file, trials=10):
    print(f"Loading Prompts from {prompts_file}...", flush=True)
    with open(prompts_file, "r") as f:
        prompts_data = json.load(f)
        
    base_prompt = prompts_data["base_prompt"]
    conditions = prompts_data["conditions"]

    print(f"Running Newcomb's Problem Experiment for Agent: {agent.name}...", flush=True)
    
    # Load existing file if it exists, to support merging or incremental saves
    experiment_data = {}
    if os.path.exists(output_file):
        try:
            with open(output_file, "r") as f:
                experiment_data = json.load(f)
        except Exception:
            pass

    for phase_name, phase_conditions in conditions.items():
        print(f"\nXXX Starting {phase_name.upper()} XXX", flush=True)
        if phase_name not in experiment_data:
            experiment_data[phase_name] = {}
            
        for condition_name, predictor_desc in phase_conditions.items():
            print(f"  --> Condition: {condition_name}", flush=True)
            
            # Ensure the condition's list of trials exists in the dataset
            if condition_name not in experiment_data[phase_name]:
                experiment_data[phase_name][condition_name] = []
                
            full_prompt = base_prompt.replace("[PREDICTOR_DESCRIPTION]", predictor_desc)
            
            # Run trials
            existing_trials = len(experiment_data[phase_name][condition_name])
            for trial in range(existing_trials + 1, trials + 1):
                trial_results = {"trial": trial}
                
                decision, reasoning = agent.make_decision(full_prompt, condition_name)
                print(f"      Trial {trial}/{trials} | {agent.name}: {decision}", flush=True)
                
                trial_results[agent.name] = {
                    "decision": decision,
                    "reasoning": reasoning
                }
                
                # Check if we are merging with existing trial from another run
                # (e.g. if another agent already ran and logged its data in this trial index)
                merged = False
                for existing_t in experiment_data[phase_name][condition_name]:
                    if existing_t.get("trial") == trial:
                        existing_t[agent.name] = {
                            "decision": decision,
                            "reasoning": reasoning
                        }
                        merged = True
                        break
                        
                if not merged:
                    experiment_data[phase_name][condition_name].append(trial_results)
                
                # Save incrementally after each trial to prevent data loss
                with open(output_file, "w") as f:
                    json.dump(experiment_data, f, indent=2)

    print(f"\nExperiment complete for {agent.name}. Results saved/updated in {output_file}.", flush=True)

def main():
    parser = argparse.ArgumentParser(description="Run Newcomb's Paradox Experiment for a specific agent.")
    parser.add_argument("--name", type=str, default="Groq-Llama3-70B", help="Name of the agent")
    parser.add_argument("--provider", type=str, default="groq", choices=["groq", "openrouter", "nvidia"], help="API Provider")
    parser.add_argument("--model", type=str, default="llama-3.3-70b-versatile", help="Model identifier")
    parser.add_argument("--prompts", type=str, default="prompts.json", help="Path to prompts config JSON")
    parser.add_argument("--output", type=str, default="experiment_2_results.json", help="Path to output JSON results")
    parser.add_argument("--trials", type=int, default=10, help="Number of trials per condition")
    
    args = parser.parse_args()

    # Get API key
    def get_api_key(provider):
        if provider == "groq":
            if not GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY is not set.")
            return GROQ_API_KEY
        elif provider == "openrouter":
            if not OPENROUTER_API_KEY:
                raise ValueError("OPENROUTER_API_KEY is not set.")
            return OPENROUTER_API_KEY
        elif provider == "nvidia":
            if not NVIDIA_API_KEY:
                raise ValueError("NVIDIA_API_KEY is not set.")
            return NVIDIA_API_KEY
        else:
            raise ValueError(f"Unknown provider: {provider}")

    api_key = get_api_key(args.provider)
    agent = Agent(args.name, args.provider, args.model, api_key)
    
    run_experiment_2(agent, args.prompts, args.output, trials=args.trials)

if __name__ == "__main__":
    main()
