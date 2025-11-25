from openai import OpenAI
from config_cases import CASES_OPENAI_KEY

client = OpenAI(api_key=CASES_OPENAI_KEY)

def generate_embeddings_batch(list_of_texts):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=list_of_texts
    )
    return [item.embedding for item in response.data]
