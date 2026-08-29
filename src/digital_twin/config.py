import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

_context_dir = Path(os.getenv("CONTEXT_DIR", "static"))
CONTEXT_DIR = _context_dir if _context_dir.is_absolute() else PROJECT_ROOT / _context_dir
