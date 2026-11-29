
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from app.retrieval.retriever import retrieve_bus_data
from app.prompts.bus_prompt import bus_prompt


# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)


# Convert retrieved documents into context
def format_context(documents):

    context = ""

    for index, doc in enumerate(documents, start=1):

        context += f"\nRecord {index}:\n"
        context += doc.page_content
        context += "\n"

    return context


# Main RAG function
def get_bus_answer(question: str):

    # Step 1: Retrieve relevant bus records
    documents = retrieve_bus_data(question)

    # Step 2: Check whether records were found
    if not documents:
        return {
            "answer": "Sorry, this information is not available in the bus database.",
            "sources": []
        }

    # Step 3: Prepare context
    context = format_context(documents)

    # Step 4: Create prompt
    messages = bus_prompt.invoke({
        "context": context,
        "question": question
    })

    # Step 5: Get answer from Groq
    response = llm.invoke(messages)

    # Step 6: Return answer and source records
    return {
        "answer": response.content,
        "sources": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in documents
        ]
    }
