from abc import ABC, abstractmethod
from agents.agent_state import AgentState
from providers.llm_connector import LLMConnector


class BaseAgent(ABC):
    def __init__(self, llm_connector: LLMConnector = None):
        self.agent_llm = llm_connector.get_llm()

    @abstractmethod
    def _agent_node(self, state: AgentState) -> AgentState:
        """Основной узел агента обработки состояния"""
        pass
