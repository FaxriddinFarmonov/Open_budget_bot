import os
from dotenv import load_dotenv

# projectapp ichidagi .env faylni o‘qish
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

BOT_TOKEN = os.getenv("8477162956:AAGeQ6hb9wRTNR_dW9gPyPYpH6zrFRqX1JE")
API_KEY = os.getenv("API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")

print("Environment variables loaded successfully")
