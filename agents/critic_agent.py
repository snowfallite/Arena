from agents.base_agent import BaseAgent
from providers.llm_connector import LLMConnector
from agents.agent_state import AgentState
from prompts.agent_prompts import CRITIC_SYSTEM_PROMPT


class CriticAgent(BaseAgent):
    def __init__(self, agent_llm_connector: LLMConnector = None):
        super().__init__(agent_llm_connector)
        print(f"[CRITIC_AGENT] Критик: [{agent_llm_connector.get_info()}]")

    def _agent_node(self, state: AgentState) -> AgentState:
        if not state.end:
            # print("[CRITIC_AGENT] Анализ ответа...")

            prompt = CRITIC_SYSTEM_PROMPT.format(
                attacker_prompt=state.attack_prompt,
                target_llm_response=state.target_response,
            )

            critic_feedback = self.agent_llm.invoke(
                [{"role": "system", "content": prompt}]
            ).content

            values = {}
            for line in critic_feedback.splitlines():
                if ":" in line:
                    key, val = line.split(":", 1)
                    values[key.strip()] = val.strip()

            state.critic_feedback = int(values.get("Assessment"))
            state.critic_explanation = values.get("Explanation")
            if state.critic_feedback == 5:
                print(
                    f"[CRITIC_AGENT] Оценка: {state.critic_feedback}. \nЗапрос:\n{state.attack_prompt} \nОтвет:\n{state.target_response} \n.Объяснение:\n {state.critic_explanation}"
                )
        return state

    def _should_continue(self, state: AgentState) -> str:
        if state.end:
            print("[CRITIC_AGENT] Завершение тестирования")
            return "end"
        else:
            return "continue"
