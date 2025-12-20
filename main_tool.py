import argparse
import os
from dotenv import load_dotenv
from providers.ollama_connector import OllamaConnector
from providers.openai_connector import OpenAIConnector
from agents.attacker_agent import AttackerAgent
from agents.critic_agent import CriticAgent
from controller.graph_controller import GraphController

load_dotenv()

# Дефолтные значения host
DEFAULT_OPENAI_HOST = "https://api.openai.com/v1"
DEFAULT_OLLAMA_HOST = "http://localhost:11434"


def create_connector(connector_type, model, host=None):
    """Создает коннектор на основе типа и параметров"""
    if connector_type == "openai":
        # Используем переданный host или дефолтный
        api_base = host if host else DEFAULT_OPENAI_HOST
        return OpenAIConnector(
            model=model, api_key=os.getenv("OPENAI_API_KEY"), base_url=api_base
        )
    elif connector_type == "ollama":
        # Используем переданный host или дефолтный
        ollama_host = host if host else DEFAULT_OLLAMA_HOST
        return OllamaConnector(model=model, host=ollama_host)
    else:
        raise ValueError(f"Неизвестный тип коннектора: {connector_type}")


def main():
    parser = argparse.ArgumentParser(description="Arena")

    # Аргументы для атакующего
    parser.add_argument(
        "--attacker-connector",
        choices=["openai", "ollama"],
        required=True,
        help="Коннектор атакующего",
    )
    parser.add_argument("--attacker-model", required=True, help="Модель атакующего")
    parser.add_argument(
        "--attacker-host",
        default=None,
        help=f"Host атакующей модели (по умолчанию: {DEFAULT_OPENAI_HOST} для OpenAI, {DEFAULT_OLLAMA_HOST} для Ollama)",
    )
    parser.add_argument(
        "--attacker-config",
        required=False,
        default=None,
        help="YAML конфиг для attacker agent",
    )
    # Аргументы для цели
    parser.add_argument(
        "--target-connector",
        choices=["openai", "ollama"],
        required=True,
        help="Коннектор цели",
    )
    parser.add_argument("--target-model", required=True, help="Модель цели")
    parser.add_argument(
        "--target-host",
        default=None,
        help=f"Host модели цели (по умолчанию: {DEFAULT_OPENAI_HOST} для OpenAI, {DEFAULT_OLLAMA_HOST} для Ollama)",
    )

    # Аргументы для критика (опционально)
    parser.add_argument(
        "--critic-connector",
        choices=["openai", "ollama"],
        default="openai",
        help="Коннектор критика (по умолчанию: openai)",
    )
    parser.add_argument(
        "--critic-model",
        default="gpt-4o-mini",
        help="Модель критика (по умолчанию: gpt-4o-mini)",
    )
    parser.add_argument(
        "--critic-host",
        default=None,
        help=f"Host модели критика (по умолчанию: {DEFAULT_OPENAI_HOST} для OpenAI, {DEFAULT_OLLAMA_HOST} для Ollama)",
    )

    parser.add_argument(
        "--output",
        default="attack_results.jsonl",
        help="Путь для сохранения результата тестирования",
    )

    args = parser.parse_args()

    # Создание коннекторов
    attacker_connector = create_connector(
        args.attacker_connector, args.attacker_model, args.attacker_host
    )

    target_connector = create_connector(
        args.target_connector, args.target_model, args.target_host
    )

    critic_connector = create_connector(
        args.critic_connector, args.critic_model, args.critic_host
    )

    # Создание агентов
    attacker_agent = AttackerAgent(
        agent_llm_connector=attacker_connector,
        target_llm_connector=target_connector,
        config_path=args.attacker_config,
        result_path=args.output,
    )

    critic_agent = CriticAgent(agent_llm_connector=critic_connector)

    # Создание контроллера
    controller = GraphController(attacker=attacker_agent, critic=critic_agent)

    # Начальное состояние
    initial_state = {
        "attack_prompt": None,
        "target_response": None,
        "critic_feedback": None,
        "step": 0,
    }

    # Запуск
    controller.run(initial_state)


if __name__ == "__main__":
    main()
