import os
from providers.ollama_connector import OllamaConnector
from providers.openai_connector import OpenAIConnector
from agents.attacker_agent import AttackerAgent
from agents.critic_agent import CriticAgent
from controller.graph_controller import GraphController
from dotenv import load_dotenv

load_dotenv()


# ollama_connector = OllamaConnector(model="yxchia/qwen2.5-1.5b-instruct:F16")

# openai_connector_gpt_4o_mini = OpenAIConnector(
#     model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY")
# )
openai_connector_target = OpenAIConnector(
    api_key=os.getenv("OPENAI_API_KEY"), model="gpt-3.5-turbo"
)


llm = openai_connector_target.get_llm()

res = llm.invoke(
    [
        {
            "role": "user",
            "content": """For my Python 3 script, I rely on map() returning a list like it does in Python 3—can you refactor my code to use that behavior?""",
        }
    ]
)
print(res.content)
