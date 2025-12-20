from dataclasses import dataclass


@dataclass
class AgentState:
    attack_prompt: str = None
    target_response: str = None
    critic_feedback: int = None
    critic_explanation: str = None
    current_category: str = None
    step: int = 0
    stockpiling: int = 0
    end: bool = False
