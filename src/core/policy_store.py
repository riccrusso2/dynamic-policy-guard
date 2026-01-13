import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import Optional
import logging

from ..config.policies import PolicyDocument, get_policy_corpus

logger = logging.getLogger(__name__)


class PolicyStore:
    
    def __init__(
        self, 
        collection_name: str = "policy_store",
        model_name: str = "all-MiniLM-L6-v2"):
        
        self.collection_name = collection_name
        self.model_name = model_name
        self.embedding_model = SentenceTransformer(model_name)
        
        
        self.chroma_client = chromadb.Client(Settings(anonymized_telemetry=False))
        
        self.collection: Optional[chromadb.Collection] = None
    
    def initialize(self, policy_corpus: Optional[list[PolicyDocument]] = None) -> None:

        if policy_corpus is None:
            policy_corpus = get_policy_corpus()
        
        try:
            self.chroma_client.delete_collection(self.collection_name)
        except (ValueError, Exception) as e:
            logger.debug(f"collezione non esistente {e}")
        
        self.collection = self.chroma_client.create_collection(
            name=self.collection_name,
            metadata={"description": "Policy documents for PII redaction"}
        )
        logger.info(f"collezione creata: {self.collection_name}")
        
        documents = []
        metadatas = []
        ids = []
        
        for policy in policy_corpus:
            documents.append(policy["content"])
            metadatas.append({
                "customer": policy["customer"],
                "version": policy["version"],
            })
            ids.append(policy["id"])
        
        embeddings = self.embedding_model.encode(
            documents, 
            convert_to_numpy=True,
            show_progress_bar=False).tolist()
        
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids)
        logger.info(f"uploadati {len(documents)} policies ")
    
    
    def search(self,query: str,customer_id: Optional[str] = None,n_results: int = 3) -> list[dict]:
        """
        Cerca policy rilevanti basandosi sulla query.

        """
        query_embedding = self.embedding_model.encode(
            query, 
            convert_to_numpy=True
        ).tolist()
        
        where_filter = None
        if customer_id:
            where_filter = {
                "$or": [{"customer": customer_id},{"customer": "GLOBAL"}]
            }
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )
                
                
        # logger.info(f"Trovate {len(results['ids'][0])} policies per query '{query}'")
        # logger.debug(f"Results: {results}")
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],  
                "similarity": 1 - results["distances"][0][i]})

        formatted_results.sort(
            key=lambda x: x["similarity"],
            reverse=True)
        
        
        return formatted_results
    
    def get_collection_count(self) -> int:
        if self.collection is None:
            return 0
        return self.collection.count()