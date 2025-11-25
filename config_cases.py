import os
from dotenv import load_dotenv

load_dotenv()
 
CASES_DB_URL = os.getenv("CASES_DB_URL")
CASES_OPENAI_KEY = os.getenv("CASES_OPENAI_KEY")
