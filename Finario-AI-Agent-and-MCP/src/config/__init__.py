from dotenv import load_dotenv
import os

load_dotenv()

# You can now use os.getenv('YOUR_ENV_VAR') to access environment variables
# DATABASE_URL = "postgresql://user:password@localhost:5432/finario_db"

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finario.db")
DB_NAME = os.getenv("DB_NAME", "finario_db")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
NEBIUS_API_KEY = os.getenv("NEBIUS_API_KEY", "")
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY", "")
