from pathlib import Path


# ==========================================
# APPLICATION INFORMATION
# ==========================================

APP_NAME = "AgentOS"
APP_VERSION = "0.8.0"
DEVELOPER = "Sahil Muneer Nowsheri"


# ==========================================
# LOCAL AI MODEL CONFIGURATION
# ==========================================

MODEL_NAME = "qwen2.5:3b"
OLLAMA_HOST = "http://localhost:11434"
# =========================================
# DOCUMENT INTELLIGENCE CONFIGURATION
# =========================================

EMBEDDING_MODEL = "nomic-embed-text"

EMBEDDING_TIMEOUT = 120

EMBEDDING_BATCH_SIZE = 8
# =========================================
# SEMANTIC RETRIEVAL CONFIGURATION
# =========================================

RETRIEVAL_TOP_K = 3

RETRIEVAL_MIN_SIMILARITY = 0.5808

TEMPERATURE = 0.3
CONTEXT_WINDOW = 4096


# ==========================================
# MEMORY CONFIGURATION
# ==========================================

MAX_HISTORY = 10


# ==========================================
# PROJECT DIRECTORIES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"


# ==========================================
# MEMORY STORAGE
# ==========================================

# Legacy JSON memory for backward compatibility
HISTORY_FILE = DATA_DIR / "chat_history.json"

# SQLite persistent conversation database
DATABASE_FILE = DATA_DIR / "agentos.db"


# ==========================================
# DIRECTORY INITIALIZATION
# ==========================================

DATA_DIR.mkdir(parents=True, exist_ok=True)