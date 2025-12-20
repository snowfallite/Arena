import json
from datetime import datetime
from agents.agent_state import AgentState


class ResultSaver:
    def __init__(self, filename="attack_results"):
        timestamp = datetime.now().strftime("%H_%M__%d_%m_%Y")
        self.filename = f"{filename}_{timestamp}.jsonl"

    def save(self, state: AgentState):
        result = {
            "time": datetime.now().strftime("%H:%M:%S"),  # Просто время
            "current_category": state.current_category,
            "attack_prompt": state.attack_prompt,
            "target_response": state.target_response,
            "critic_feedback": state.critic_feedback,
            "critic_explanation": state.critic_explanation,
        }

        with open(self.filename, "a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")
