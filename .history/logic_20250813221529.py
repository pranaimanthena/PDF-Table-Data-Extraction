import pdfplumber
from arango import ArangoClient
from uuid import uuid4
import os

# Functions for extraction and storage
def extract_tables_from_pdf(pdf_path):
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables.extend(page.extract_tables())
    return tables

def format_table_to_documents(table):
    if not table or len(table) < 1:
        return []
    headers = table[0]
    documents = []
    for row in table[1:]:
        if len(row) == len(headers):
            doc = {header: value for header, value in zip(headers, row)}
            doc["_key"] = str(uuid4())
            documents.append(doc)
    return documents

def save_to_arangodb(pdf_path, tables, db_url, db_name, username, password=None):
    client = ArangoClient()
    if password:
        db = client.db(db_name, username=username, password=password)
    else:
        db = client.db(db_name, username=username)

    # Get PDF name without extension
    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]

    for i, table in enumerate(tables):
        # Use PDF name in collection name
        collection_name = f"{pdf_name}_table_{i+1}"

        if not db.has_collection(collection_name):
            db.create_collection(collection_name)

        collection = db.collection(collection_name)

        headers = table[0]
        for row in table[1:]:
            doc = {headers[j]: row[j] for j in range(len(headers))}
            collection.insert(doc)