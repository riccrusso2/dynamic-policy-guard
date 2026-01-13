
from langgraph.graph import StateGraph, END
from .policy_store import PolicyStore
from ..api.models import RedactionState
from .graph_nodes import RedactionGraphNodes


def create_redaction_graph(policy_store: PolicyStore) -> StateGraph:

    nodes = RedactionGraphNodes(policy_store)
    graph = StateGraph(RedactionState)
    
    graph.add_node("retrieval", nodes.retrieval_node)
    graph.add_node("matching", nodes.matching_node)
    graph.add_node("application", nodes.application_node)
    graph.add_node("reconstruction", nodes.reconstruction_node)
    
    graph.set_entry_point("retrieval")
    graph.add_edge("retrieval", "matching")
    graph.add_edge("matching", "application")
    graph.add_edge("application", "reconstruction")
    graph.add_edge("reconstruction", END)
    
    compiled_graph = graph.compile()
    
    return compiled_graph


def execute_redaction_graph(graph: StateGraph,customer_id: str,text: str,entities: list,policy_version: str = None) -> RedactionState:
    """
    Esegue il grafo 
    """
    
    
    initial_state = RedactionState(
        customer_id=customer_id,
        policy_version=policy_version,
        text=text,
        entities=entities,
        documents=[],
        entity_actions=[],
        redacted_text="",
        final_actions=[]
    )
    
    final_state = graph.invoke(initial_state)
    
    
    return final_state

