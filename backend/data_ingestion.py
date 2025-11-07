import os
import fitz  
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import re

MONGO_URI = "mongodb://localhost:27017"   
COLLECTION_NAME = "documents"
PDF_FOLDER = "./data_pdfs"  
FAISS_INDEX_PATH = "./faiss_index.index"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

model = SentenceTransformer('all-MiniLM-L6-v2')

def clean_text(text):
    text = re.sub(r'\s+', ' ', text)  
    return text.strip()

def chunk_text(text, max_words=400):
    words = text.split()
    for i in range(0, len(words), max_words):
        yield ' '.join(words[i:i + max_words])

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    return clean_text(full_text)

def process_pdfs():
    texts = []
    metadata = []
    all_embeddings = []

    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            path = os.path.join(PDF_FOLDER, file)
            print(f"📘 Processing {file}...")
            text = extract_text_from_pdf(path)

            for chunk in chunk_text(text):
                embedding = model.encode(chunk)
                collection.insert_one({"filename": file, "text": chunk})
                all_embeddings.append(embedding)
                metadata.append(file)
                texts.append(chunk)

    embeddings_np = np.array(all_embeddings).astype('float32')
    index = faiss.IndexFlatL2(embeddings_np.shape[1])
    index.add(embeddings_np)
    faiss.write_index(index, FAISS_INDEX_PATH)
    print(f"✅ FAISS index saved to {FAISS_INDEX_PATH}")
    print(f"✅ Stored {len(texts)} chunks in MongoDB")

if __name__ == "__main__":
    os.makedirs(PDF_FOLDER, exist_ok=True)
    process_pdfs()
