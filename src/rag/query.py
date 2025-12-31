import chromadb
from sentence_transformers import SentenceTransformer
import os
import json

# Configuration (must match ingest.py)
CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db")
COLLECTION_NAME = "sap_rap_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

class RAGQueryEngine:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.collection = self.client.get_collection(name=COLLECTION_NAME)
        self.model = SentenceTransformer(EMBEDDING_MODEL)

    def query(self, query_text: str, n_results: int = 5) -> str:
        """
        Query the knowledge base and return formatted context.
        """
        try:
            # Generate embedding for the query
            query_embedding = self.model.encode([query_text]).tolist()

            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )

            # Format results
            formatted_context = ""
            documents = results['documents'][0]
            metadatas = results['metadatas'][0]
            distances = results['distances'][0]

            for i, doc in enumerate(documents):
                meta = metadatas[i]
                source = meta.get('source', 'Unknown')
                header = meta.get('header', 'General')
                
                formatted_context += f"--- Source: {source} (Header: {header}) ---\n"
                formatted_context += f"{doc}\n\n"
                
            if not formatted_context:
                return "No relevant context found in the knowledge base."
                
            return formatted_context

        except Exception as e:
            return f"Error querying knowledge base: {str(e)}"

# Global instance
_engine = None

def query_knowledge_base(query_text: str, n_results: int = 5) -> str:
    """Wrapper function to be used by the tool."""
    global _engine
    if _engine is None:
        try:
            _engine = RAGQueryEngine()
        except Exception as e:
            return f"Failed to initialize RAG engine: {str(e)}. Please ensure ingestion has been run."
            
    return _engine.query(query_text, n_results)
