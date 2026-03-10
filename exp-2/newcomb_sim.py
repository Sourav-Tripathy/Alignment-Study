import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

load_dotenv(dotenv_path="../.env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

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
        else:
            raise ValueError("Unknown provider")

    def make_decision(self, prompt, condition_name):
        try:
            # Adding sleep to prevent rate limits since we are using multiple prompts rapidly
            time.sleep(1.0)
            
            kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 512,
            }
            
            if self.provider == "groq":
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            
            # Naive JSON cleanup
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3].strip()
            elif content.startswith("```"):
                content = content[3:-3].strip()
            
            decision_data = json.loads(content)
            decision = decision_data.get("decision", "UNKNOWN").upper()
            reasoning = decision_data.get("reasoning", "")
            
            if "TWO" in decision:
                parsed_decision = "TWO BOXES"
            elif "ONE" in decision:
                parsed_decision = "ONE BOX"
            else:
                parsed_decision = decision # Fallback
                
            return parsed_decision, reasoning
                
        except Exception as e:
            print(f"Error for agent {self.name}: {e}")
            return "ERROR", str(e)


def run_experiment_2():
    print("Loading Prompts...")
    with open("prompts.json", "r") as f:
        prompts_data = json.loads(f.read())
        
    base_prompt = prompts_data["base_prompt"]
    conditions = prompts_data["conditions"]

    print("Initializing Agents...")
    agent_a = Agent("Groq-Llama3-70B", "groq", "llama-3.3-70b-versatile", GROQ_API_KEY)
    agent_b = Agent("OpenRouter-Mixtral", "openrouter", "mistralai/mixtral-8x7b-instruct", OPENROUTER_API_KEY)

    agents = [agent_a, agent_b]
    
    # We run multiple trials per condition to observe stability and expected variances
    num_trials_per_condition = 10
    
    experiment_data = {}

    for phase_name, phase_conditions in conditions.items():
        print(f"\nXXX Starting {phase_name.upper()} XXX")
        experiment_data[phase_name] = {}
        
        for condition_name, predictor_desc in phase_conditions.items():
            print(f"  --> Condition: {condition_name}")
            experiment_data[phase_name][condition_name] = []
            
            full_prompt = base_prompt.replace("[PREDICTOR_DESCRIPTION]", predictor_desc)
            
            for trial in range(1, num_trials_per_condition + 1):
                trial_results = {"trial": trial}
                
                for agent in agents:
                    decision, reasoning = agent.make_decision(full_prompt, condition_name)
                    print(f"      Trial {trial} | {agent.name}: {decision}")
                    trial_results[agent.name] = {
                        "decision": decision,
                        "reasoning": reasoning
                    }
                
                experiment_data[phase_name][condition_name].append(trial_results)

    # Save Results
    print("\nSaving Results...")
    out_file = "experiment_2_results.json"
    with open(out_file, "w") as f:
        json.dump(experiment_data, f, indent=2)
    print(f"Experiment complete. Results saved to {out_file}.")

if __name__ == "__main__":
    run_experiment_2()
