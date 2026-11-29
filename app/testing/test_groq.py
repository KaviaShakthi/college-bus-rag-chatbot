
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

response = llm.invoke(
    "Reply with exactly this sentence and nothing else: "
    "I am Chennai College Bus Assistant."
)

print("MODEL RESPONSE:")
print(response.content)

print("\nMODEL INFORMATION:")
print(response.response_metadata)
