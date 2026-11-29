from pathlib import Path
import csv

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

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

# -----------------------------------
# METADATA COLUMNS
# -----------------------------------

METADATA_COLUMNS = [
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
]

# -----------------------------------
# LOAD CSV AS DOCUMENTS
# -----------------------------------

def load_csv_documents(csv_path: Path):

    documents = []

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file has no column headers.")

        missing_columns = [
            column for column in METADATA_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(
                f"Missing CSV columns: {missing_columns}"
            )

        for row_number, row in enumerate(reader, start=1):

            # All CSV fields are included in searchable text
            page_content = "\n".join(
                f"{key}: {value}"
                for key, value in row.items()
                if value and value.strip()
            )

            if not page_content.strip():
                continue

            # Keep useful fields as metadata too
            metadata = {
                column: row.get(column, "")
                for column in METADATA_COLUMNS
            }

            metadata["row"] = row_number

            document = Document(
                page_content=page_content,
                metadata=metadata
            )

            documents.append(document)

    return documents

# -----------------------------------
# INGEST DATA INTO CHROMADB
# -----------------------------------

def ingest_csv(csv_path: Path = CSV_PATH) -> int:

    csv_path = csv_path.expanduser().resolve()

    if not csv_path.is_file():
        raise FileNotFoundError(
            f"CSV file not found: {csv_path}"
        )

    # Load CSV documents
    documents = load_csv_documents(csv_path)

    if not documents:
        raise ValueError("CSV contains no valid data rows.")

    # Initialize embedding model
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={
            "normalize_embeddings": True
        }
    )

    # Connect to ChromaDB
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    # Generate stable IDs
    document_ids = [
        f"{csv_path.stem}-{doc.metadata['row']}"
        for doc in documents
    ]

    # Add or update documents
    vector_store.add_documents(
        documents=documents,
        ids=document_ids
    )

    return len(documents)

# -----------------------------------
# RUN INGESTION
# -----------------------------------

if __name__ == "__main__":

    try:
        ingested_count = ingest_csv()

        print("\nIngestion completed successfully!")
        print(f"Total records: {ingested_count}")
        print(f"ChromaDB location: {CHROMA_PATH}")

    except Exception as error:
        print(f"\nIngestion failed: {error}")
        raise