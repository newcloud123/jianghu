import os

# LLM API Configuration
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://token-plan-sgp.xiaomimimo.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "mimo-v2.5-pro")

# Embedding API Configuration (SiliconFlow BGE-M3)
EMBEDDING_API_KEY = os.getenv("EMBEDDING_API_KEY", "")
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_BASE_URL", "https://api.siliconflow.cn/v1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
EMBEDDING_DIM = 1024

# LightRAG Working Directory
RAG_WORKING_DIR = os.getenv(
    "RAG_WORKING_DIR",
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "rag_storage")
)

# Characters JSON cache
CHARACTERS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "characters.json"
)

# Scenes JSON cache
SCENES_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "scenes.json"
)

# Server
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
