import pdfplumber
from arango import ArangoClient
from uuid import uuid4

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

def save_to_arangodb(tables, db_url, db_name, username, password):
    client = ArangoClient()
    db = client.db(db_name, username=username, password=password, verify=False)

    result_messages = []
    for i, table in enumerate(tables):
        collection_name = f"pdf_table_{uuid4().hex[:8]}"
        if not db.has_collection(collection_name):
            collection = db.create_collection(collection_name)
        else:
            collection = db.collection(collection_name)

        documents = format_table_to_documents(table)
        if documents:
            collection.insert_many(documents)
            result_messages.append(f"Table {i+1} saved in collection `{collection_name}`")
        else:
            result_messages.append(f"Table {i+1} skipped (no data)")
    return result_messages
import pdfplumber
from arango import ArangoClient
from uuid import uuid4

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

def save_to_arangodb(tables, db_url, db_name, username, password):
    client = ArangoClient()
    db = client.db(db_name, username=username, password=password, verify=False)

    result_messages = []
    for i, table in enumerate(tables):
        collection_name = f"pdf_table_{uuid4().hex[:8]}"
        if not db.has_collection(collection_name):
            collection = db.create_collection(collection_name)
        else:
            collection = db.collection(collection_name)

        documents = format_table_to_documents(table)
        if documents:
            collection.insert_many(documents)
            result_messages.append(f"Table {i+1} saved in collection `{collection_name}`")
        else:
            result_messages.append(f"Table {i+1} skipped (no data)")
    return result_messages
