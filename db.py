import psycopg2
from config_cases import CASES_DB_URL

# Connect to the DB
conn = psycopg2.connect(CASES_DB_URL)
cursor = conn.cursor()
