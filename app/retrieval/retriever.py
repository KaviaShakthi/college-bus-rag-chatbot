
from pathlib import Path
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHROMA_PATH = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "bus_stop_records"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Load vector store only once
@lru_cache(maxsize=1)
def get_vector_store():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True}
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    return vector_store

# Create retriever
@lru_cache(maxsize=1)
def get_retriever():

    vector_store = get_vector_store()

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5}
    )

    return retriever

# Retrieve relevant bus records
def retrieve_bus_data(question: str):

    retriever = get_retriever()

    documents = retriever.invoke(question)

    return documents