import os

files = [
    "utils/logger.py",
    "rag_pipeline.py",
    "mcp_tools.py",
    "chatbot.py",
    "app.py",
    ".env",
    "requirements.txt"
]

for file in files:
    os.makedirs(os.path.dirname(file), exist_ok=True) if os.path.dirname(file) else None
    with open(file, "w") as f:
        pass
    print(f"Created: {file}")