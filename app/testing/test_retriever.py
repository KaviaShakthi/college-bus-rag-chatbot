
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.retrieval.retriever import retrieve_bus_data

question = "Which buses stop at Tambaram?"

documents = retrieve_bus_data(question)

print(f"\nRetrieved {len(documents)} records\n")

for index, doc in enumerate(documents, start=1):
    print(f"--- Record {index} ---")
    print(doc.page_content)
    print("Metadata:", doc.metadata)
    print()
