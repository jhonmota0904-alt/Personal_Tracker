from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
LOGS_DIR = BACKEND_DIR / 'logs'
LOGS_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = BACKEND_DIR / 'tarefas.db'