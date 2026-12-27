
from backend.rag.text_splitter import split_text

text = """
Python is a programming language.
It is used in AI and data science.

SQL is used for database management.
LangChain helps developers build LLM applications.
"""

chunks = split_text(text, chunk_size=60, chunk_overlap=10)

print("CHUNKS:")

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}:")
    print(chunk)

print("\nTotal chunks:", len(chunks))
