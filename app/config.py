import os
from dotenv import load_dotenv
load_dotenv()

ARTIFACTS_DIR = os.path.abspath(os.getenv("ARTIFACTS_DIR", "artifacts"))
SUMMARIES_DIR = os.path.join(ARTIFACTS_DIR, "summaries")
MERGED_DIR = os.path.join(ARTIFACTS_DIR, "merged")
INDEX_DIR = os.path.join(ARTIFACTS_DIR, "index")
UPLOADS_DIR = os.path.join(ARTIFACTS_DIR, "uploads")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")

USE_OPENAI_EMBEDDINGS = os.getenv("USE_OPENAI_EMBEDDINGS", "true").lower() == "true"

INCLUDE_GLOBS = [
    "**/*.java",
    "**/*.xml",
    "**/*.yml",
    "**/*.yaml",
    "**/*.properties",
    "**/*.gradle",
    "**/pom.xml",
]
EXCLUDE_GLOBS = [
    "**/target/**",
    "**/build/**",
    "**/.git/**",
    "**/.idea/**",
    "**/.vscode/**",
]

MAX_FILE_CHARS = 180000
TEMPERATURE = 0.0
