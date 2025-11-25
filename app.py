from fastapi import FastAPI, APIRouter
from schemas import QueryRequest
from db import conn, cursor
from config_cases import CASES_OPENAI_KEY

from embeddings_cases import generate_embeddings_batch
from openai import OpenAI

client_llm = OpenAI(api_key=CASES_OPENAI_KEY)

app = FastAPI()

@app.post("/case-ask")
async def case_ask(body: QueryRequest):
    try:
        query_text = body.query
        k = body.k

        # 1. Create embedding of user query
        emb = generate_embeddings_batch([query_text])[0]

        # 2. Retrieve nearest case records
        cursor.execute("""
            SELECT data
            FROM case_records
            ORDER BY embedding <-> %s::vector
            LIMIT %s
        """, (emb, k))

        rows = cursor.fetchall()

        # 3. Build strict context
        context = ""
        for (data,) in rows:
            context += "Case Record:\n"
            context += f"  Symptoms: {data.get('symptoms', [])}\n"
            context += f"  Causes: {data.get('causes', [])}\n"
            context += f"  Disease: {data.get('disease', '')}\n"
            context += f"  Medicine: {data.get('medicine', [])}\n\n"

        # Log context
        print("\n====== CASE RAG CONTEXT SENT TO OPENAI ======\n")
        print(context)
        print("\n=============================================\n")

        # 4. Strict RAG prompt (NO HALLUCINATIONS)
        prompt = f"""
You must answer ONLY using the provided case data.
You are NOT allowed to use any medical knowledge outside this context.

User Query:
{query_text}

CASE DATA (ONLY THESE ARE ALLOWED):
{context}

Provide the answer ONLY from these records.
"""

        # 5. OpenAI response
        response = client_llm.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        answer = response.choices[0].message.content

        return {"answer": answer}

    except Exception as e:
        return {"error": str(e)}
