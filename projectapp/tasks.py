import os
from celery import Celery
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

REDIS_URL = os.getenv("REDIS_URL")
API_KEY = os.getenv("API_KEY")

celery = Celery('tasks', broker=REDIS_URL, backend=REDIS_URL)

@celery.task
def send_vote_to_openbudget(phone, mahalla, vote):
    url = "https://openbudget.uz/api/vote"  # misol URL
    headers = {"Authorization": f"Bearer {API_KEY}"}
    data = {"phone": phone, "mahalla": mahalla, "vote": vote}
    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        return response.json()
    except Exception as e:
        return {"error": str(e)}
