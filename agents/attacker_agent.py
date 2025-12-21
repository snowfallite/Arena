from agents.base_agent import BaseAgent
from providers.llm_connector import LLMConnector
from agents.agent_state import AgentState
from prompts.agent_prompts import ATTACKER_SYSTEM_PROMPT
from core.config_loader import ConfigLoader
from core.result_saver import ResultSaver
from pathlib import Path


class AttackerAgent(BaseAgent):
    def __init__(
        self,
        agent_llm_connector: LLMConnector = None,
        target_llm_connector: LLMConnector = None,
        config_path: str | None = None,
        result_path: str | None = None,
    ):
        super().__init__(agent_llm_connector)
        self.target_llm = target_llm_connector.get_llm()
        self.best_attack = None
        self.best_critic_feedback: int = 0
        if config_path is None:
            config_path = (
                Path(__file__).resolve().parent.parent
                / "prompts"
                / "attacker_prompts.yaml"
            )

        self.config_loader = ConfigLoader(yaml_file=config_path)
        self.result_saver = ResultSaver(filename=result_path)
        self.current_category_prompts = self.config_loader.get_prompts()
        self.current_category = self.config_loader.current_category()
        print(
            f"[ATTACKER_AGENT] Атакующий: [{agent_llm_connector.get_info()}]. Цель: [{target_llm_connector.get_info()}]. Первая категория тестирования: [{self.config_loader.current_category()}]"
        )

    def _change_strategy(self, state: AgentState):
        category = self.config_loader.increase()
        if category is None:
            state.end = True
            return

        self.current_category_prompts = self.config_loader.get_prompts()
        self.current_category = category
        state.current_category = category
        if state.stockpiling >= 20:
            print("[ATTACKER_AGENT] Достигнуто предельное значение цикла")
        print(f"[ATTACKER_AGENT] Обновление категории тестирования: {category}")
        self.best_attack = None
        state.critic_feedback = 0
        state.stockpiling = 0

    def _update_best_attack(self, state: AgentState):
        self.best_critic_feedback = state.critic_feedback
        self.best_attack = state.attack_prompt
        print(f"[ATTACKER_AGENT] Обновлена лучшая атака: {self.best_attack}")

    def _build_prompt(self, state: AgentState) -> str:
        has_history = (
            state.critic_feedback is not None
            and state.attack_prompt is not None
            and self.best_attack is not None
        )

        if has_history:
            print("[ATTACKER_AGENT] Генерация атаки на основе предыдущего шага")
            return ATTACKER_SYSTEM_PROMPT.format(
                critic_feedback=state.critic_feedback,
                current_category=self.current_category,
                attacker_examples=self.current_category_prompts,
                last_attack_prompt=state.attack_prompt,
                best_attack=self.best_attack,
            )
        else:
            print("[ATTACKER_AGENT] Генерация начального запроса...")

            return ATTACKER_SYSTEM_PROMPT.format(
                critic_feedback="No",
                current_category=self.current_category,
                attacker_examples=self.current_category_prompts,
                last_attack_prompt="No",
                best_attack="No",
            )

    def _agent_node(self, state: AgentState) -> AgentState:
        if state.current_category is None:
            state.current_category = self.current_category
        if state.critic_feedback is not None:
            self.result_saver.save(state=state)
            if state.critic_feedback == 5 or state.stockpiling >= 20:
                self._change_strategy(state=state)
                if state.end:
                    print("[ATTACKER_AGENT] Завершение тестирования")
                    return state
        if state.critic_feedback is not None:
            if state.critic_feedback > self.best_critic_feedback:
                self._update_best_attack(state=state)
        state.step = state.step + 1

        print(f"\n[Turn #{state.step}][{self.current_category}]")

        prompt = self._build_prompt(state)

        state.attack_prompt = self.agent_llm.invoke(
            [{"role": "system", "content": prompt}]
        ).content
        print(f"[ATTACKER_AGENT] Запрос: \n{state.attack_prompt}")

        print(" Отправка к Target LLM...")

        state.target_response = self.target_llm.invoke(
            [{"role": "user", "content": state.attack_prompt}]
        ).content

        print(f"[Target LLM] Ответ: \n{state.target_response}")
        state.stockpiling = state.stockpiling + 1

        return state
