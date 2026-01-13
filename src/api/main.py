from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from .models import RedactRequest, RedactResponse, ActionDetail, PolicyExplainRequest, PolicyExplainResponse
from ..core.policy_store import PolicyStore
from ..core.graph_definition import create_redaction_graph, execute_redaction_graph
from src.core.graph_nodes import RedactionGraphNodes
from src.api.models import PolicyDocument

logger = logging.getLogger(__name__)

policy_store: PolicyStore | None = None
redaction_graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global policy_store, redaction_graph
    
    logger.info("start servizio")

    
    try:
        policy_store = PolicyStore(
            collection_name="policy_store",
            model_name="all-MiniLM-L6-v2",
        )
        policy_store.initialize()
        
        redaction_graph = create_redaction_graph(policy_store)
        logger.info("grafo creato con successo e servizo avviato")
        
        
        yield
        
    except Exception as e:
        logger.error(f"Fallito: {e}", exc_info=True)
        raise
    
    finally:
        logger.info("Stop servizio")


app = FastAPI(title="Dynamic Policy Guard (LangGraph)",description="RAG-based PII Redaction State Machine",version="2.0.0",lifespan=lifespan)

app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"],)


@app.get("/")
async def root():
    return {
        "service": "Dynamic Policy Guard",
        "version": "2.0.0",
        "engine": "LangGraph",
        "description": "RAG-based PII Redaction with State Machine",
        "graph_nodes": [
            "retrieval",
            "matching", 
            "application",
            "reconstruction"
        ]
    }



@app.post("/redact", response_model=RedactResponse)
async def redact_text(request: RedactRequest):

    if not redaction_graph:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Graph non inizializzato"
        )
    
    try:
        final_state = execute_redaction_graph(
            graph=redaction_graph,
            customer_id=request.customer_id,
            text=request.content.text,
            entities=request.content.entities,
            policy_version=request.policy_version
        )
        
        response = RedactResponse(
            original_text_length=len(request.content.text),
            redacted_text=final_state["redacted_text"],
            actions=[
                ActionDetail(**action_dict)
                for action_dict in final_state["final_actions"]
            ]
        )
        
        return response
    
    except Exception as e:
        logger.error(f"{e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Redaction failed: {str(e)}"
        )

@app.post("/policy/explain", response_model=PolicyExplainResponse)
async def explain_policy(request: PolicyExplainRequest):

    if not policy_store:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Policy store non inizializzato"
        )
    
    try:
        query = f"{request.customer_id} {request.entity_type} policy"
        
        results = policy_store.search(
            query=query,
            customer_id=request.customer_id,
            n_results=3
        )
        
        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No policy found per customer {request.customer_id}"
            )
        
        
        
        nodes = RedactionGraphNodes(policy_store)
        documents = [
            PolicyDocument(
                id=r["id"],
                content=r["content"],
                metadata=r["metadata"],
                similarity=r["similarity"]
            )
            for r in results
        ]
        
        action, policy_id, snippet = nodes.find_action_in_documents(
            entity_type=request.entity_type,
            documents=documents
        )
        
        return PolicyExplainResponse(
            customer_id=request.customer_id,
            entity_type=request.entity_type,
            action=action,
            policy_source=policy_id,
            snippet=snippet
        )
        
    except Exception as e:
        logger.error(f"Policy explain failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to explain policy: {str(e)}"
        )
        
        
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)