import os
from dotenv import load_dotenv

load_dotenv()
groq_key=os.getenv("GROQ_API_KEY")
jina_keyy=os.getenv("JINA_API_KEY")


DATA_FILE_PATH = os.path.join("data", "hr_policy.txt")
VECTOR_STORE_PATH=os.path.join("data","faiss_index")

#llm models and embedding model
LLM_MODEL_NAME = "openai/gpt-oss-20b"
EMBEDDING_MODEL_NAME = "jina-embeddings-v2-base-en"
GUARD_MODEL_NAME = "openai/gpt-oss-safeguard-20b"

## CHUNK / TEXT SPLITTING CONFIG 

CHUNK_SIZE = 500
CHUNK_OVERLAP = 60

# RETRIVAL RESULTS 
TOP_K_RESULTS = 3


LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT")

## SYSTEM INSTRUCTIONS 
SYSTEM_PROMPT = (
    "You are a friendly HR assistant. Always use the search_hr_policy tool to look up "
    "facts before answering. If the answer isn't in the search results, say you don't know "
    "instead of guessing."
)