import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "hotel_reservation"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.environ["DB_PASSWORD"]
}

def get_connection():
    """PostgreSQL veritabanına yeni bir bağlantı döndürür."""
    return psycopg2.connect(**DB_CONFIG)