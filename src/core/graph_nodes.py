
import logging
import re
from typing import List
from src.core.policy_store import PolicyStore
from src.strategies.implementations import StrategyRegistry
from ..api.models import RedactionState, PolicyDocument, EntityAction
logger = logging.getLogger(__name__)


class RedactionGraphNodes:
    """
    Collezione di nodi per il grafo di redaction.
    """
    
    def __init__(self, policy_store: PolicyStore):
        self.policy_store = policy_store
        self.strategy_registry = StrategyRegistry
    
    def retrieval_node(self, state: RedactionState) -> RedactionState:
        """
        NODO 1: Retrieval semantico 
        """
        
        entity_types = list(set(e.type for e in state["entities"]))
        query = f"{state['customer_id']} {' '.join(entity_types)} policy"
        
        results = self.policy_store.search(
            query=query,
            customer_id=state["customer_id"],
            n_results=3 
        )
        
        documents = [
            PolicyDocument(
                id=res["id"],
                content=res["content"],
                metadata=res["metadata"],
                similarity=res["similarity"]
            )
            for res in results
        ]
        
        
        state["documents"] = documents
        
        return state
    
    def matching_node(self, state: RedactionState) -> RedactionState:
        """
        NODO 2: Matching 
        """
        
        entity_actions = []
        
        for entity in state["entities"]:
            action, policy_id, snippet = self.find_action_in_documents(
                entity_type=entity.type,
                documents=state["documents"])
            
            entity_actions.append(EntityAction(
                entity=entity,
                action=action,
                policy_id=policy_id,
                snippet=snippet,
                redacted_value=None ))
            
        
        
        state["entity_actions"] = entity_actions
        
        return state
    
    def application_node(self, state: RedactionState) -> RedactionState:
        """
        NODO 3: applica le trasformazioni
        """

        for entity_action in state["entity_actions"]:
            try:
                strategy = self.strategy_registry.get_strategy(entity_action.action)
                redacted_value = strategy.apply(entity_action.entity.value)
                
                entity_action.redacted_value = redacted_value

                
            except ValueError as e:
                logger.error(f"errore, default faccio REDACT")
                fallback_strategy = self.strategy_registry.get_strategy("REDACT")
                entity_action.redacted_value = fallback_strategy.apply(entity_action.entity.value)
                entity_action.action = "REDACT"
        return state
    
    def reconstruction_node(self, state: RedactionState) -> RedactionState:
        """
        NODO 4: Ricostruzione del testo redatto
        """
    
        
        sorted_actions = sorted(
            state["entity_actions"],
            key=lambda ea: ea.entity.start)
        
        result_parts = []
        last_end = 0
        
        for entity_action in sorted_actions:
            entity = entity_action.entity
            
            result_parts.append(state["text"][last_end:entity.start])
            
            result_parts.append(entity_action.redacted_value)
            
            last_end = entity.end
        
        result_parts.append(state["text"][last_end:])
        
        redacted_text = ''.join(result_parts)
        
        final_actions = [
            {
                "entity_type": ea.entity.type,
                "original_value": ea.entity.value,
                "redacted_value": ea.redacted_value,
                "applied_action": ea.action,
                "policy_source": ea.policy_id,
                "justification": ea.snippet
            }
            for ea in sorted_actions
        ]
        
        
        state["redacted_text"] = redacted_text
        state["final_actions"] = final_actions
        
        return state

    def find_action_in_documents(self, entity_type: str, documents: List[PolicyDocument]) -> tuple[str, str, str]:
        """
        Determina l'azione da applicare a un entity_type 
        """

        ACTION_KEYWORDS = {
            "REDACT": ["redact", "sostituisci", "rimuovi", "redacted"],
            "HASH": ["hash", "hashare", "sha-256", "sha256"],
            "MASK_LAST_4": ["mask_last_4", "maschera", "ultimi 4"],
            "KEEP": ["keep", "mantieni", "pubblici"]
        }

        entity = entity_type.lower()

        for doc in documents:
            for line in doc.content.splitlines():
                line_lower = line.lower()

                if entity not in line_lower:
                    continue

                for action, keywords in ACTION_KEYWORDS.items():
                    if any(keyword in line_lower for keyword in keywords):
                        return action, doc.id, line.strip()

        return (
            "REDACT",
            documents[0].id if documents else "POL-GLOBAL",
            "nessuna regola trovata,applico redact"
        )

    

