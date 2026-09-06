import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./college_ai.db")
APP_NAME = "College AI"
APP_VERSION = "1.0.0"
