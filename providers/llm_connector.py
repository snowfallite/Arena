from abc import ABC, abstractmethod
from typing import Any


class LLMConnector(ABC):
    """Базовый класс для различных способов подключения LLM"""

    @abstractmethod
    def get_llm(self, **kwargs) -> Any:
        """Возвращет объект выбранного коннектора LLM"""
        pass

    @abstractmethod
    def get_info(self) -> str:
        """Возвращет имя модели выбранного коннектора LLM"""
        pass
