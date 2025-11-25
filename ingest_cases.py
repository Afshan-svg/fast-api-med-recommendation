import json
import psycopg2
import time

from embeddings_cases import generate_embeddings_batch
from config_cases import CASES_DB_URL

INPUT_FILE = "/home/sji-goa-69/Desktop/icr-call-spread-bidder/cases.json"
BATCH_SIZE = 50


def parse_dob(dob_str):
    if not dob_str:
        return None
    try:
        d, m, y = dob_str.split("-")
        return f"{y}-{m}-{d}"
    except:
        return None


def build_text(record):
    symptoms = ", ".join(record.get("symptoms", []))
    causes = ", ".join(record.get("causes", []))
    disease = record.get("disease", "")
    medicine = ", ".join(record.get("medicine", []))

    return (
        f"Disease: {disease}. "
        f"Symptoms: {symptoms}. "
        f"Causes: {causes}. "
        f"Medicine: {medicine}. "
        f"Gender: {record.get('gender', '')}."
    )


def main():
    conn = psycopg2.connect(CASES_DB_URL)
    cur = conn.cursor()

    print("Loading cleaned.json...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        records = json.load(f)

    total = len(records)
    inserted = 0

    print(f"Total records to insert: {total}")

    for i in range(0, total, BATCH_SIZE):
        batch = records[i:i + BATCH_SIZE]

        texts = [build_text(rec) for rec in batch]
        embeddings = generate_embeddings_batch(texts)

        for rec, emb in zip(batch, embeddings):
            dob = parse_dob(rec.get("date_of_birth"))
            gender = rec.get("gender")

            cur.execute(
                """
                INSERT INTO case_records (date_of_birth, gender, data, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                (dob, gender, json.dumps(rec), emb)
            )
            inserted += 1

        conn.commit()
        print(f"Inserted {inserted}/{total}")
        time.sleep(0.1)

    conn.close()
    print("DONE INGESTION 🎉")


if __name__ == "__main__":
    main()
