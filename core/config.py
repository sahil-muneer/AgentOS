from pathlib import Path

APP_NAME = "AgentOS"
APP_VERSION = "0.3.0"
DEVELOPER = "Sahil"

MODEL_NAME = "qwen2.5:3b"
OLLAMA_HOST = "http://localhost:11434"

TEMPERATURE = 0.3
MAX_HISTORY = 10
CONTEXT_WINDOW = 4096

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
HISTORY_FILE = DATA_DIR / "chat_history.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)