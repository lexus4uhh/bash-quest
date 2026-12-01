from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
DATA_DIR = BASE_DIR / "data"
RESPONSES_CSV = DATA_DIR / "responses.csv"

VIRTUAL_HOME = "/home/student"
EXEC_TIMEOUT = 5
