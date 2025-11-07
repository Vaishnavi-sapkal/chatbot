from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from pymongo import MongoClient

# Step 1: Load FAISS index
index = faiss.read_index("faiss_index.index")

# Step 2: Connect to MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["chatbot_db"]
collection = db["documents"]

# Step 3: Load model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Step 4: User question
query = input("Ask your question: ")

# Step 5: Convert query to embedding
query_embedding = model.encode([query])
query_embedding = np.array(query_embedding).astype("float32")

# Step 6: Search top 3 similar chunks
D, I = index.search(query_embedding, k=3)

# Step 7: Display top results
print("\n🔍 Top matches from your knowledge base:")
# for idx in I[0]:
#     doc = collection.find().skip(idx).limit(1)[0]
#     print("—", doc["chunk"][:200], "...\n")
for idx in I[0]:
    idx = int(idx)  # ✅ Convert NumPy int64 to Python int
    doc = collection.find().skip(idx).limit(1)[0]
    print("—", doc["text"][:200], "...\n")


