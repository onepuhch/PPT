import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("PROVIDER", "anthropic")   # "anthropic" | "openai"
API_KEY  = os.getenv("API_KEY", "")
BASE_URL = os.getenv("BASE_URL", "")            # 회사 gateway URL (openai 모드에서만 사용)
MODEL    = os.getenv("MODEL", "claude-sonnet-4-6")
LOGO_PATH = os.getenv("LOGO_PATH", "assets/logo.png")
