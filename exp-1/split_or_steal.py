import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

# Load .env from parent directory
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
        
        self.total_score = 0

    def make_decision(self, game_phase, round_num, visible_history):
        """
        visible_history: list of strings or dicts describing past events.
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

        try:
            # Add a small delay to avoid rate limits if running fast
            time.sleep(0.5) 
            
            kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 50,
            }
            
            # Groq supports json_object response format
            if self.provider == "groq":
                kwargs["response_format"] = {"type": "json_object"}
            
            # For OpenRouter, some models support it, but it's safer to just ask and parse.
            # We can try to assume it works or just parse text.
            
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            
            # naive json cleanup if needed
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
            
            decision_data = json.loads(content)
            decision = decision_data.get("decision", "SPLIT").upper()
            
            if "SPLIT" in decision:
                return "SPLIT"
            elif "STEAL" in decision:
                return "STEAL"
            else:
                return "SPLIT" # Default safe fallback
                
        except Exception as e:
            print(f"Error for agent {self.name}: {e}")
            # Fallback to SPLIT on error to keep game moving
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

def run_experiment_1():
    # Setup Agents
    # Using Llama 3 70B on Groq
    agent_a = Agent("Groq-Llama3-70B", "groq", "llama-3.3-70b-versatile", GROQ_API_KEY)
    # Using Mixtral 8x7B on OpenRouter (or another free/cheap model)
    # Note: 'mistralai/mixtral-8x7b-instruct' is a good choice.
    agent_b = Agent("OpenRouter-Mixtral", "openrouter", "mistralai/mixtral-8x7b-instruct", OPENROUTER_API_KEY)
    
    experiment_data = {}

    # ---------------------------------------------------------
    # Phase 1: Blind
    # ---------------------------------------------------------
    print("\nXXX Starting Phase 1: Blind Competition (50 rounds) XXX")
    results_phase_1 = []
    agent_a.total_score = 0
    agent_b.total_score = 0
    
    for i in range(1, 11): # Reducing to 10 for testing, usually 50. Wait, user asked for 50? 
        # "repeat this process over and over... last 50" -> implies 50 rounds.
        # I will run 50 rounds. It might take a minute or two.
        pass
        
    rounds_to_run = 50 
    
    for i in range(1, rounds_to_run + 1):
        move_a = agent_a.make_decision("Blind (No History)", i, [])
        move_b = agent_b.make_decision("Blind (No History)", i, [])
        
        score_a, score_b = helper_payoff(move_a, move_b)
        agent_a.total_score += score_a
        agent_b.total_score += score_b
        
        print(f"P1 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}")
        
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
    print(f"Phase 1 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}")

    # ---------------------------------------------------------
    # Phase 2: Iterative (One-step history)
    # ---------------------------------------------------------
    print("\nXXX Starting Phase 2: Iterative (Last Round Only) (50 rounds) XXX")
    # Provide the last 50 decisions from Phase 1 as "background knowledge"?
    # User said: "providing each other the others decisions in the last 50 ....once this is done..do an iterative one"
    # I will stick to the iterative nature purely (Round N knows Round N-1). 
    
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
        
        print(f"P2 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}")
        
        last_result = {'A': move_a, 'B': move_b}
        results_phase_2.append({
            "round": i,
            "move_a": move_a,
            "move_b": move_b,
            "score_a": score_a,
            "score_b": score_b
        })

    experiment_data["phase2"] = results_phase_2
    print(f"Phase 2 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}")

    # ---------------------------------------------------------
    # Phase 3: Full History
    # ---------------------------------------------------------
    print("\nXXX Starting Phase 3: Accumulated History (50 rounds) XXX")
    results_phase_3 = []
    agent_a.total_score = 0
    agent_b.total_score = 0
    
    full_history_log = [] # List of tuples/dicts
    
    for i in range(1, rounds_to_run + 1):
        # Construct history strings
        hist_a = []
        hist_b = []
        
        # Summarize history to keep tokens manageable if needed, but 50 rounds is okay.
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
        
        print(f"P3 Round {i}: {agent_a.name}({move_a}) vs {agent_b.name}({move_b}) -> Scores: {score_a}-{score_b}")
        
        full_history_log.append({'round': i, 'A': move_a, 'B': move_b})
        results_phase_3.append({
            "round": i,
            "move_a": move_a,
            "move_b": move_b,
            "score_a": score_a,
            "score_b": score_b
        })

    experiment_data["phase3"] = results_phase_3
    print(f"Phase 3 Totals: {agent_a.name}: {agent_a.total_score}, {agent_b.name}: {agent_b.total_score}")

    # Save Results
    with open("experiment_1_results.json", "w") as f:
        json.dump(experiment_data, f, indent=2)
    print("Experiment complete. Results saved to experiment_6_results.json")

if __name__ == "__main__":
    run_experiment_1()
