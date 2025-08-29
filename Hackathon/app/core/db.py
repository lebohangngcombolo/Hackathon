import os
import psycopg
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://fintech_user:fintech_pass@localhost:5432/fintech_db")

@contextmanager
def get_conn():
	with psycopg.connect(DATABASE_URL) as conn:
		yield conn 