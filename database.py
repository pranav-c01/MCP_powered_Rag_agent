import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, UnstructuredPowerPointLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

def generate_file_summary(text_content):
    """Uses Groq to summarize the file for the agent's awareness."""
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "Briefly describe what kind of information is in this document in one sentence. "
        "Focus on the topics covered. Document snippet: {text}"
    )
    chain = prompt | llm
    # Summarize based on the first 3000 characters
    summary = chain.invoke({"text": text_content[:3000]})
    return summary.content

def process_internal_resources():
    source_dir = "./internal_resources"
    if not os.path.exists(source_dir):
        os.makedirs(source_dir)
        print("Created ./internal_resources folder. Add files and run again.")
        return

    loaders = {".pdf": PyPDFLoader, ".pptx": UnstructuredPowerPointLoader, ".txt": TextLoader}
    all_chunks = []
    manifest = []

    print("--- Starting Ingestion ---")
    for file in os.listdir(source_dir):
        ext = os.path.splitext(file)[1].lower()
        if ext in loaders:
            print(f"Processing: {file}")
            loader = loaders[ext](os.path.join(source_dir, file))
            raw_docs = loader.load()
            
            # 1. Generate a summary for this file
            full_text = " ".join([d.page_content for d in raw_docs])
            summary = generate_file_summary(full_text)
            manifest.append(f"- {file}: {summary}")

            # 2. Add metadata to chunks
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
            chunks = text_splitter.split_documents(raw_docs)
            for chunk in chunks:
                chunk.metadata.update({"source": file, "summary": summary})
            all_chunks.extend(chunks)

    # 3. Save Manifest for the Chatbot Tool description
    with open("vector_manifest.txt", "w") as f:
        f.write("\n".join(manifest))

    # 4. Vectorize and Upsert
    # Dimension for all-MiniLM-L6-v2 is 384
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index_name = os.getenv("PINECONE_INDEX_NAME")

    if index_name not in pc.list_indexes().names():
        pc.create_index(name=index_name, dimension=384, metric='cosine', 
                        spec=ServerlessSpec(cloud='aws', region='us-east-1'))

    PineconeVectorStore.from_documents(all_chunks, embeddings, index_name=index_name)
    print("✅ Successfully updated Pinecone with metadata.")

if __name__ == "__main__":
    process_internal_resources()