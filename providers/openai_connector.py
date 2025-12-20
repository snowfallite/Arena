from .llm_connector import LLMConnector
from langchain_openai import ChatOpenAI


class OpenAIConnector(LLMConnector):
    """Коннектор OpenAI"""

    def __init__(self, model: str, api_key: str = None, **kwargs):
        if model is None:
            raise ValueError("[OpenAI] Укажите имя модели")
        if api_key is None:
            raise ValueError("[OpenAI] Укажите API ключ")
        self.llm = ChatOpenAI(model=model, api_key=api_key, **kwargs)

    def get_llm(self) -> ChatOpenAI:
        """Возвращет объект класса ChatOpenAI"""
        return self.llm

    def get_info(self) -> str:
        """Возвращет имя модели"""
        return self.llm.model_name
