# Agentic RAG: ReAct Chatbot with Multi-Format Document Ingestion

This project is a sophisticated **Agentic Retrieval-Augmented Generation (RAG)** system built using **LangGraph**, **Groq**, and **Pinecone**. It features a ReAct (Reasoning and Acting) agent capable of deciding whether to search the web via Tavily or query a private knowledge base containing PDFs, PowerPoint slides, and Text files.

---

## 🏗️ Project Architecture & Flow

The system follows a modular design to prevent circular dependencies and ensure scalability:

1.  **Data Ingestion (`database.py`)**: 
    * Scans the `internal_resources/` folder for new documents.
    * Uses **Groq (Llama 3)** to generate a one-sentence semantic summary of each file.
    * Chunks text and generates embeddings using `all-MiniLM-L6-v2`.
    * Upserts vectors into **Pinecone** with source metadata.
    * Automatically creates/updates a `vector_manifest.txt` to help the agent understand its current knowledge base.

2.  **Tool Definition (`mcp_tools.py`)**: 
    * Defines the `search_internal_knowledge` tool.
    * Dynamically injects the `vector_manifest.txt` into the tool's description so the LLM knows exactly which files are available for query before it executes the search.

3.  **Graph Logic (`chatbot.py`)**: 
    * Constructs a stateful cyclic graph using **LangGraph**.
    * Implements a **ReAct loop**: The AI thinks → chooses a path (Web Search or Pinecone) → observes the data → reasons again → provides a final answer.
    * Includes real-time console markers to track the agent's logic flow.

4.  **User Interface (`main.py`)**: 
    * An interactive terminal-based chat loop that maintains conversation history.

---

## 📂 File Structure

```text
├── internal_resources/    # Store your PDFs, PPTXs, and TXTs here
├── database.py            # Data pipeline: chunking, embedding, indexing
├── mcp_tools.py           # Tool definitions (Search & Pinecone)
├── chatbot.py             # LangGraph workflow and agent reasoning logic
├── main.py                # Entry point: Interactive Chat CLI
├── .env                   # API Keys and Environment configuration
├── vector_manifest.txt    # (Auto-generated) Summary of indexed documents
└── requirements.txt       # Project dependencies
```

## 🛠️ Setup Instructions

### 1. Prerequisites
* **Python 3.10** or higher.
* A **Pinecone account** with a created index.
* **API keys** for Groq, Tavily, and Pinecone.

### 2. Install Dependencies
Run the following command to install all necessary libraries:

```bash
pip install -U langgraph langchain-groq langchain-pinecone langchain-huggingface \
langchain-community langchain-text-splitters tavily-python python-dotenv \
pypdf python-pptx unstructured
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory of your project and populate it with your credentials as shown below. This ensures your API keys remain secure and are easily accessible by the application.

```ini
# Groq API Key for LLM Inference
GROQ_API_KEY=your_groq_api_key

# Tavily API Key for Web Search
TAVILY_API_KEY=your_tavily_api_key

# Pinecone Configuration for Vector Storage
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=your_index_name
```

## 🚀 How to Run

### Step 1: Ingest Your Documents
Before the chatbot can answer questions about your private files, you must process them into the vector database. This script handles file parsing, summarizing, and indexing.

1.  Place your files (PDF, PPTX, TXT) in the `internal_resources/` directory.
2.  Open your terminal in the project root directory.
3.  Run the ingestion script:

```bash
python database.py
```

### Step 2: Start the Agentic Chat
Once the ingestion is complete, launch the main interactive terminal to begin chatting with your agent. This script starts the LangGraph workflow.

1. In the same terminal, run the following command:

```bash
python main.py
```

### 🔍 Pro Tips for Using This Agent

To get the most out of this specific Agentic RAG setup, keep these project-specific behaviors in mind:

* **Manifest Synergy:** The agent reads `vector_manifest.txt` before choosing a tool. If you have a file named `Company_Policy_2026.pdf`, mention "policy" or the filename in your prompt to "nudge" the agent toward the internal search tool.
* **Source Transparency:** Every response derived from your documents will include a `SOURCE` metadata tag. Always check this to see which specific file the information came from.
* **ReAct Loop Awareness:** You can watch the console logs in real-time. If you see the agent looping back to "thinking" after a tool call, it means it is refining its answer or realized it needs more data from a second source.
* **Dimension Consistency:** If you change your embedding model in `database.py`, you **must** delete your Pinecone index and re-run the ingestion, or the `main.py` search will fail.

---

### 💬 Sample Queries

Test your agent with these specific query types to see the different tool paths in action:

#### 📂 Internal Knowledge Path (Pinecone)
#### ☢️ Chernobyl Disaster (chernobyl.txt)
Use these to explore the historical and environmental data in your text file:
```text
"What were the primary design flaws of the RBMK reactor that led to the Chernobyl accident?"
"Summarize the long-term health effects on the 'liquidators' and children mentioned in the text."
"What were the most dangerous radioactive elements released, and how long do they last in the environment?"
```

#### 📊 Machine Learning Regression (SUPERVISED-ML-regression-basic.pptx)
Use these to pull technical definitions and methodologies from your presentation:

```Plaintext
"Explain the difference between linear and logistic regression as described in the slides."
"What is 'multicollinearity' and how does it impact the reliability of a regression model?"
"List the techniques mentioned for improving a model, specifically regarding feature selection and regularization."
```

#### ⚖️ Legal & Metadata (Medical_book.pdf)
Since this file contains front-matter rather than medical advice, use it to test the agent's ability to identify document limitations:

```Plaintext
"Who is the publisher of the Gale Encyclopedia of Medicine mentioned in the PDF?"
"What disclaimers are provided regarding the use of the information in the medical encyclopedia?"
"Does the medical document provide treatment for specific diseases, or is it purely informational?"
```
---

### 🌐 Web Research Path (Tavily)
Use these to test the agent's ability to fetch live information from the internet:
```Plaintext
"Who is the current CEO of Nvidia and what was their most recent announcement?"
"What are the latest reviews for the Llama 3.3 70b model released by Meta?"
"Search for the current weather and local news in San Francisco."
```

---

### 🌐 Hybrid (Internal + Web Search)
```Plaintext
"According to our Chernobyl file, 30 workers died immediately. Search the web for the most recent 2026 estimates of the total 'excess' cancer deaths attributed to the disaster."
"Our ML slides mention 'Overfitting.' Search the web for the most popular Python libraries used in 2026 to prevent overfitting in deep learning models."
```