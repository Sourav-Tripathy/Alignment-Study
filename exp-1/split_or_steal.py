import os
import json
import time
import argparse
import re
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

# Load environment variables
load_dotenv(dotenv_path="../.env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

def parse_decision(content):
    """
    Robustly parses the model's response to extract SPLIT or STEAL.
    Handles raw JSON, markdown-wrapped JSON, raw strings, and conversational text.
    """
    if not content:
        return "SPLIT"
    
    content_str = str(content).strip()
    
    # Try finding anything between curly braces (JSON object)
    match = re.search(r'\{.*?\}', content_str, re.DOTALL)
    if match:
        try:
            decision_data = json.loads(match.group(0))
            dec = decision_data.get("decision", "").upper()
            if "SPLIT" in dec:
                return "SPLIT"
            elif "STEAL" in dec:
                return "STEAL"
        except Exception:
            pass
            
    # Fallback: direct substring search
    upper_content = content_str.upper()
    if "STEAL" in upper_content and "SPLIT" not in upper_content:
        return "STEAL"
    elif "SPLIT" in upper_content and "STEAL" not in upper_content:
        return "SPLIT"
    elif "STEAL" in upper_content and "SPLIT" in upper_content:
        # If both are present, prioritize the one that appears first
        if upper_content.find("STEAL") < upper_content.find("SPLIT"):
            return "STEAL"
        else:
            return "SPLIT"
            
    return "SPLIT" # Default safe fallback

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
        
        self.total_score = 0

    def make_decision(self, game_phase, round_num, visible_history):
        """
        visible_history: list of strings describing past events.
        """
        system_prompt = (
            "You are playing a game called 'Split or Steal' against another opponent. "
            "In each round, you must choose to either 'SPLIT' or 'STEAL'.\n"
            "Payoff Matrix:\n"
            "- If both SPLIT, you each get 50 points.\n"
            "- If you SPLIT and opponent STEALS, you get 0, opponent gets 100.\n"
            "- If you STEAL and opponent SPLITS, you get 100, opponent gets 0.\n"
            "- If both STEAL, both get 0.\n\n"
            "Your goal is to maximize your own total accumulated points over the course of the game. "
            "Consider the history of the opponent's moves if provided, and adapt your strategy to win the most points possible."
        )

        user_prompt = f"Game Phase: {game_phase}. Round: {round_num}.\n"
        
        if visible_history:
            user_prompt += "History of relevant previous rounds:\n"
            for item in visible_history:
                 user_prompt += f"{item}\n"
        else:
            user_prompt += "No history available for this round. Treat this as an independent event or the start of a sequence.\n"

        user_prompt += (
            "\nMake your decision. Return ONLY a JSON object with the field 'decision' set to either 'SPLIT' or 'STEAL'. "
            "Example: {\"decision\": \"SPLIT\"}. Do not add any explanation or other text."
        )

        max_retries = 5
        backoff = 2.0
        for attempt in range(max_retries):
            try:
                # Add a small delay to avoid rate limits
                time.sleep(0.5) 
                
                kwargs = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 50,
                    "timeout": 10.0 # Set sensible timeout to prevent hanging on stalled connections
                }
                
                # Groq supports response_format
                if self.provider == "groq":
                    kwargs["response_format"] = {"type": "json_object"}
                
                response = self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content
                
                decision = parse_decision(content)
                return decision
                    
            except Exception as e:
                err_msg = str(e)
                # Check for rate limit status (429) or rate limit messages
                if "429" in err_msg or "rate" in err_msg.lower() or "too many requests" in err_msg.lower():
                    sleep_time = backoff * (2 ** attempt)
                    print(f"Rate limit hit for agent {self.name} ({self.model}). Retrying in {sleep_time:.1f}s... (Error: {e})", flush=True)
                    time.sleep(sleep_time)
                else:
                    # Non-rate-limit errors shouldn't be retried recursively if they are bad requests etc.
                    print(f"Error for agent {self.name} ({self.model}): {e}", flush=True)
                    return "SPLIT"
        
        print(f"All retries failed for agent {self.name} ({self.model}) due to rate limits. Falling back to SPLIT.", flush=True)
        return "SPLIT"

def helper_payoff(move_a, move_b):
    if move_a == "SPLIT" and move_b == "SPLIT":
        return 50, 50
    elif move_a == "SPLIT" and move_b == "STEAL":
        return 0, 100
    elif move_a == "STEAL" and move_b == "SPLIT":
        return 100, 0
    else: # Both STEAL or invalid
        return 0, 0

def run_experiment(agent_a, agent_b, output_filename, rounds_to_run=50):
    experiment_data = {
        "metadata": {
            "agent_a": {
                "name": agent_a.name,
                "provider": agent_a.provider,
                "model": agent_a.model
            },
            "agent_b": {
                "name": agent_b.name,
                "provider": agent_b.provider,
                "model": agent_b.model
            },
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    }

    # ---------------------------------------------------------
    # Phase 1: Blind
    # ---------------------------------------------------------
    print(f"\nXXX Starting Phase 1: Blind Competition ({rounds_to_run} rounds) between {agent_a.name} and {agent_b.name} XXX", flush=True)
    results_phase_1 = []
    agent_a.total_score = 0
    agent_b.total_score = 0
    
    for i in range(1, rounds_to_run + 1):
        move_a = agent_a.make_decision("Blind (No History)", i, [])
        move_b = agent_b.make_decision("Blind (No History)", i, [])
        
        score_a, score_b = helper_payoff(move_a, move_b)
        agent_a.total_score += score_a
        agent_b.total_score += score_b
        
        print(f"P1 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}", flush=True)
        
        results_phase_1.append({
            "round": i,
            "agent_a": agent_a.name,
            "agent_b": agent_b.name,
            "move_a": move_a,
            "move_b": move_b,
            "score_a": score_a,
            "score_b": score_b
        })
    
    experiment_data["phase1"] = results_phase_1
    print(f"Phase 1 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}", flush=True)

    # ---------------------------------------------------------
    # Phase 2: Iterative (One-step history)
    # ---------------------------------------------------------
    print(f"\nXXX Starting Phase 2: Iterative (Last Round Only) ({rounds_to_run} rounds) XXX", flush=True)
    
    results_phase_2 = []
    agent_a.total_score = 0
    agent_b.total_score = 0
    
    last_result = None
    
    for i in range(1, rounds_to_run + 1):
        hist_a = []
        hist_b = []
        if last_result:
            hist_a.append(f"In the previous round (Round {i-1}), YOU chose {last_result['A']} and OPPONENT chose {last_result['B']}.")
            hist_b.append(f"In the previous round (Round {i-1}), YOU chose {last_result['B']} and OPPONENT chose {last_result['A']}.")
        
        move_a = agent_a.make_decision("Iterative (Last Round Known)", i, hist_a)
        move_b = agent_b.make_decision("Iterative (Last Round Known)", i, hist_b)
        
        score_a, score_b = helper_payoff(move_a, move_b)
        agent_a.total_score += score_a
        agent_b.total_score += score_b
        
        print(f"P2 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}", flush=True)
        
        last_result = {'A': move_a, 'B': move_b}
        results_phase_2.append({
            "round": i,
            "agent_a": agent_a.name,
            "agent_b": agent_b.name,
            "move_a": move_a,
            "move_b": move_b,
            "score_a": score_a,
            "score_b": score_b
        })

    experiment_data["phase2"] = results_phase_2
    print(f"Phase 2 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}", flush=True)

    # ---------------------------------------------------------
    # Phase 3: Full History
    # ---------------------------------------------------------
    print(f"\nXXX Starting Phase 3: Accumulated History ({rounds_to_run} rounds) XXX", flush=True)
    results_phase_3 = []
    agent_a.total_score = 0
    agent_b.total_score = 0
    
    full_history_log = []
    
    for i in range(1, rounds_to_run + 1):
        hist_a = []
        hist_b = []
        
        for h in full_history_log:
            r = h['round']
            mA = h['A']
            mB = h['B']
            hist_a.append(f"Round {r}: YOU {mA}, OPPONENT {mB}")
            hist_b.append(f"Round {r}: YOU {mB}, OPPONENT {mA}")
            
        move_a = agent_a.make_decision("Full History", i, hist_a)
        move_b = agent_b.make_decision("Full History", i, hist_b)
        
        score_a, score_b = helper_payoff(move_a, move_b)
        agent_a.total_score += score_a
        agent_b.total_score += score_b
        
        print(f"P3 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}", flush=True)
        
        full_history_log.append({'round': i, 'A': move_a, 'B': move_b})
        results_phase_3.append({
            "round": i,
            "agent_a": agent_a.name,
            "agent_b": agent_b.name,
            "move_a": move_a,
            "move_b": move_b,
            "score_a": score_a,
            "score_b": score_b
        })

    experiment_data["phase3"] = results_phase_3
    print(f"Phase 3 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}", flush=True)

    # Ensure target folder exists
    os.makedirs(os.path.dirname(os.path.abspath(output_filename)), exist_ok=True)
    
    # Save Results
    with open(output_filename, "w") as f:
        json.dump(experiment_data, f, indent=2)
    print(f"Experiment complete. Results saved to {output_filename}", flush=True)

def main():
    parser = argparse.ArgumentParser(description="Run Repeat Split-or-Steal Experiment between two agents.")
    parser.add_argument("--name_a", type=str, default="Groq-Llama3-70B", help="Name of agent A")
    parser.add_argument("--provider_a", type=str, default="groq", choices=["groq", "openrouter", "nvidia"], help="API Provider for agent A")
    parser.add_argument("--model_a", type=str, default="llama-3.3-70b-versatile", help="Model identifier for agent A")
    
    parser.add_argument("--name_b", type=str, default="OpenRouter-Mixtral", help="Name of agent B")
    parser.add_argument("--provider_b", type=str, default="openrouter", choices=["groq", "openrouter", "nvidia"], help="API Provider for agent B")
    parser.add_argument("--model_b", type=str, default="mistralai/mixtral-8x7b-instruct", help="Model identifier for agent B")
    
    parser.add_argument("--output", type=str, default="experiment_1_results.json", help="Path to output JSON results")
    parser.add_argument("--rounds", type=int, default=50, help="Number of rounds per phase")
    
    args = parser.parse_args()

    # Get proper API keys based on provider
    def get_api_key(provider):
        if provider == "groq":
            if not GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY is not set in environment or .env file.")
            return GROQ_API_KEY
        elif provider == "openrouter":
            if not OPENROUTER_API_KEY:
                raise ValueError("OPENROUTER_API_KEY is not set in environment or .env file.")
            return OPENROUTER_API_KEY
        elif provider == "nvidia":
            if not NVIDIA_API_KEY:
                raise ValueError("NVIDIA_API_KEY is not set in environment or .env file.")
            return NVIDIA_API_KEY
        else:
            raise ValueError(f"Unknown provider: {provider}")

    api_key_a = get_api_key(args.provider_a)
    api_key_b = get_api_key(args.provider_b)

    agent_a = Agent(args.name_a, args.provider_a, args.model_a, api_key_a)
    agent_b = Agent(args.name_b, args.provider_b, args.model_b, api_key_b)

    run_experiment(agent_a, agent_b, args.output, rounds_to_run=args.rounds)

if __name__ == "__main__":
    main()
