import pdfplumber
import os
from arango import ArangoClient

def extract_tables_and_store(pdf_path, db_url, db_name, username, password=None):
    # Connect to ArangoDB
    client = ArangoClient()
    if password:
        db = client.db(db_name, username=username, password=password)
    else:
        db = client.db(db_name, username=username)

    # Get PDF name without extension for dynamic collection naming
    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]

    with pdfplumber.open(pdf_path) as pdf:
        table_count = 0
        for page_number, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            for table in tables:
                table_count += 1
                # Generate collection name based on PDF name
                collection_name = f"{pdf_name}_table_{table_count}"

                # Create collection if it doesn't exist
                if not db.has_collection(collection_name):
                    db.create_collection(collection_name)

                collection = db.collection(collection_name)

                # Store table rows as documents
                headers = table[0]
                for row in table[1:]:
                    doc = {headers[i]: row[i] for i in range(len(headers))}
                    collection.insert(doc)

    return table_count
