from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.document_loaders import CSVLoader
from langchain_huggingface import HuggingFaceEmbeddings

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = (
    PROJECT_ROOT
    / "app"
    / "knowledge"
    / "all_stops_bus_driver_contact_DEMO.csv"
)
CHROMA_PATH = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = "bus_stop_records"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

METADATA_COLUMNS = (
    "stop_name",
    "locality",
    "bus_number",
    "bus_id",
    "driver_name_fictional",
    "driver_contact_placeholder",
    "morning_pickup_time",
    "evening_drop_time",
    "bus_status",
    "data_label",
)


def ingest_csv(csv_path: Path = CSV_PATH) -> int:
    """Embed CSV rows and upsert them into the persistent Chroma collection."""
    csv_path = csv_path.expanduser().resolve()
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    documents = CSVLoader(
        file_path=str(csv_path),
        encoding="utf-8",
        content_columns=METADATA_COLUMNS,
        metadata_columns=METADATA_COLUMNS,
    ).load()
    if not documents:
        raise ValueError(f"CSV file contains no data rows: {csv_path}")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True}, #meaning for this
    )
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH),
    )

    document_ids = [
        f"{csv_path.stem}-{document.metadata['row']}" for document in documents
    ]
    vector_store.add_documents(documents=documents, ids=document_ids)
    return len(documents)


if __name__ == "__main__":
    ingested_count = ingest_csv()
    print(f"Ingested {ingested_count} CSV rows into Chroma.")