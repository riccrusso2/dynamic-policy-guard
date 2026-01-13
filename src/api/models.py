from pydantic import BaseModel, Field, field_validator
from enum import Enum
from typing import TypedDict, List, Optional, Dict, Any

class EntityType(str, Enum):
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    NAME = "NAME"
    SSN = "SSN"


class Entity(BaseModel):

    type: EntityType
    value: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)

    @field_validator("end")
    @classmethod
    def end_must_be_greater_than_start(cls, end, info):
        start = info.data.get("start")
        if start is not None and end <= start:
            raise ValueError("end deve essere maggiore di start")
        return end
    
    
class ContentInput(BaseModel):
    text: str = Field(min_length=1)
    entities: List[Entity]



class RedactRequest(BaseModel):
    """
    Richiesta di redazione del contenuto.
    """
    customer_id: str
    policy_version: Optional[str] = None
    content: ContentInput


class PolicyExplainRequest(BaseModel):
    """
    Richiesta di spiegazione della policy
    """
    customer_id: str
    entity_type: EntityType


class ActionDetail(BaseModel):
    """
    Dettaglio di una singola azione applicata
    """
    entity_type: EntityType
    original_value: str
    redacted_value: str
    applied_action: str
    policy_source: str
    justification: str


class RedactResponse(BaseModel):
    """
    Risultato della redazione
    """
    original_text_length: int
    redacted_text: str
    actions: List[ActionDetail]


class PolicyExplainResponse(BaseModel):
    """
    Spiegazione del comportamento della policy
    """
    customer_id: str
    entity_type: EntityType
    action: str
    policy_source: str
    snippet: str



class PolicyDocument(BaseModel):
    """Documento di policy recuperato dal vector store."""
    id: str
    content: str
    metadata: Dict[str, Any]
    similarity: float


class EntityAction(BaseModel):
    """Azione determinata per una specifica entità."""
    entity: Entity
    action: str  
    policy_id: str
    snippet: str
    redacted_value: Optional[str] = None 


class RedactionState(TypedDict, total=False):
    """
    Stato globale che fluisce attraverso il grafo LangGraph
    
    """
    customer_id: str
    policy_version: Optional[str]
    text: str
    entities: List[Entity]
    
    # dopo retrieval
    documents: List[PolicyDocument]
    
    # dopo match cpon i documenti
    entity_actions: List[EntityAction]
    

    
    # ricostruzione finale
    redacted_text: str
    final_actions: List[Dict[str, Any]]  
    