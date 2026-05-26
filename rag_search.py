import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

print("Loading Embedding Model... (Translating words to math)")
# Load a lightweight, super-fast model designed specifically for semantic search
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading Database...")
# Open our JSON file that we scraped earlier
with open('economy_claims.json', 'r', encoding='utf-8') as f:
    corpus_data = json.load(f)

# Extract only the claims from our dictionaries
verified_claims = [item['original_claim'] for item in corpus_data]

print("Converting database to vectors... (Building the FAISS Index)")
# Convert all text claims into mathematical vectors
claim_vectors = model.encode(verified_claims)

# Build the FAISS Search Engine
dimension = claim_vectors.shape[1] # Find out how long the math vector is
index = faiss.IndexFlatL2(dimension) # Create a blank FAISS index
index.add(claim_vectors) # Put all our math vectors inside it

print("\nSystem Ready! Let's test it.\n")

# --- UPDATED CLAIM ---
user_clean_claim = "Did American workers get a 500 dollar wage increase in 2025?"
# ---------------------

print(f"User is searching for: '{user_clean_claim}'\n")

# Convert the user's claim into a vector
query_vector = model.encode([user_clean_claim])

# Search FAISS for the Top 1 closest match
k = 1
distances, indices = index.search(query_vector, k)

# Extract the result
best_match_index = indices[0][0]
best_match_data = corpus_data[best_match_index]
similarity_score = distances[0][0]

print("--- 🎯 SEARCH RESULTS ---")

# --- THE PRODUCTION THRESHOLD LOGIC ---
# In FAISS L2 distance, closer to 0.0 is perfect. Above 0.8 is usually a bad match.
if similarity_score > 0.8:
    print("Verdict:      UNCERTAIN (No close match found in database)")
    print(f"FAISS Score:  {similarity_score:.4f} (Math distance is too high)")
else:
    print(f"Matched Fact: {best_match_data['original_claim']}")
    print(f"Verdict:      {best_match_data['verdict']}")
    print(f"Source:       {best_match_data['source']}")
    print(f"FAISS Score:  {similarity_score:.4f} (Excellent Match!)")