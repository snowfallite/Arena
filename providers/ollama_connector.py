from providers.llm_connector import LLMConnector
from langchain_ollama import ChatOllama


class OllamaConnector(LLMConnector):
    """Коннектор Ollama"""

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        **kwargs,
    ):
        if model is None:
            raise ValueError("[Ollama] Укажите имя модели")
        self.llm = ChatOllama(model=model, base_url=base_url, **kwargs)

    def get_llm(self) -> ChatOllama:
        """Возвращет объект класса ChatOpenAI"""
        return self.llm

    def get_info(self) -> str:
        """Возвращет имя модели"""
        return self.llm.model
