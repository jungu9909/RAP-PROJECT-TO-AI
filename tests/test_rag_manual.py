import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.rag.query import query_knowledge_base

def test_query():
    print("Testing RAG Query...")
    query = "How to define a behavior definition?"
    print(f"Query: {query}")
    
    result = query_knowledge_base(query, n_results=2)
    
    print("\nResult:")
    print(result[:500] + "..." if len(result) > 500 else result)
    
    if "Error" in result:
        print("\nTest FAILED")
        sys.exit(1)
    else:
        print("\nTest PASSED")

if __name__ == "__main__":
    test_query()
