import ollama

from backend.config import OLLAMA_MODEL, OLLAMA_HOST


client = ollama.AsyncClient(host=OLLAMA_HOST)


async def generate_response(messages):

    response = await client.chat(
        model=OLLAMA_MODEL,
        messages=messages
    )

    return response["message"]["content"]