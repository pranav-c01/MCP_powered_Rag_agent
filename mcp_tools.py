import os
from langchain_core.tools import tool
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_community.tools.tavily_search import TavilySearchResults
from dotenv import load_dotenv

load_dotenv()

def get_all_tools():
    """
    Initializes and returns the suite of tools for the agent.
    Reads the vector_manifest.txt to provide the LLM with a 
    list of available internal documents.
    """
    
    # 1. Load the manifest of indexed files
    manifest_content = "No internal documents have been indexed yet."
    if os.path.exists("vector_manifest.txt"):
        with open("vector_manifest.txt", "r") as f:
            manifest_content = f.read()

    @tool
    def search_internal_knowledge(query: str) -> str:
        """
        Search the internal knowledge base for company documents, 
        policies, and private reports. Use this tool when the user 
        asks about internal data not available on the public web.
        """
        # Initialize embeddings (Matches the 1024-dim index in database.py)
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        
        # Connect to existing Pinecone vector store
        vectorstore = PineconeVectorStore(
            index_name=os.getenv("PINECONE_INDEX_NAME"), 
            embedding=embeddings
        )
        
        # Perform similarity search
        docs = vectorstore.similarity_search(query, k=3)
        
        # Format results with source metadata
        results = []
        for d in docs:
            source = d.metadata.get('source', 'Unknown Document')
            results.append(f"SOURCE: {source}\nCONTENT: {d.page_content}")
            
        return "\n\n---\n\n".join(results)

    # 2. Update the tool description dynamically with the file manifest
    # This helps the LLM know EXACTLY which files are in the database.
    search_internal_knowledge.description = (
        f"Search internal documents. Current knowledge base contains:\n{manifest_content}"
    )

    # 3. Initialize the Web Search Tool
    tavily_tool = TavilySearchResults(max_results=3)

    return [tavily_tool, search_internal_knowledge]