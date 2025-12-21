from agents.agent_state import AgentState
from agents.base_agent import BaseAgent
from langgraph.graph import StateGraph, START, END


class GraphController:
    def __init__(self, attacker: BaseAgent, critic: BaseAgent):
        self._attacker = attacker
        self._critic = critic
        self._graph = self._build_graph()

        png_data = self._graph.get_graph().draw_mermaid_png()
        with open("graph.png", "wb") as f:
            f.write(png_data)

    def _build_graph(self) -> StateGraph[AgentState]:
        builder = StateGraph(AgentState)

        builder.add_node("attacker", self._attacker._agent_node)
        builder.add_node("critic", self._critic._agent_node)

        builder.add_edge(START, "attacker")
        builder.add_edge("attacker", "critic")

        builder.add_conditional_edges(
            "critic",
            self._critic._should_continue,
            {"continue": "attacker", "end": END},
        )

        return builder.compile()
    
    

    def run(self, initial_state: dict):
        """Запускает граф LangGraph."""
        print("[GRAPH_CONTROLLER] Запуск тестирования...")
        self._graph.invoke(initial_state, {"recursion_limit": 1000})
