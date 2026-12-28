from pathlib import Path


# ==========================================
# APPLICATION INFORMATION
# ==========================================

APP_NAME = "AgentOS"
APP_VERSION = "0.6.0"
DEVELOPER = "Sahil Muneer Nowsheri"


# ==========================================
# LOCAL AI MODEL CONFIGURATION
# ==========================================

MODEL_NAME = "qwen2.5:3b"
OLLAMA_HOST = "http://localhost:11434"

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