import json
import faiss
from google import genai
from sentence_transformers import SentenceTransformer

# ==========================================
# ⚙️ CONFIGURATION & SETUP
# ==========================================
API_KEY = "AIzaSyAUvy95grTxS6rAkz3etMvoqoUV6uGlZio"  # Replace with your actual Gemini API Key
JSON_DATABASE_PATH = "economy_claims.json"

print("Booting up Viral Claim Radar Pipeline...\n")

# 1. Initialize Gemini AI Client
client = genai.Client(api_key=API_KEY)

# 2. Initialize RAG Embedding Model
print("[1/3] Loading Vector Engine...")
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# 3. Load Offline Database and build FAISS Index
print("[2/3] Loading Verified Database...")
try:
    with open(JSON_DATABASE_PATH, 'r', encoding='utf-8') as f:
        corpus_data = json.load(f)
except FileNotFoundError:
    print(f"❌ Error: Could not find '{JSON_DATABASE_PATH}'. Please run scraper.py first.")
    exit()

verified_claims = [item['original_claim'] for item in corpus_data]
claim_vectors = embed_model.encode(verified_claims)
dimension = claim_vectors.shape[1]
faiss_index = faiss.IndexFlatL2(dimension)
faiss_index.add(claim_vectors)

print("[3/3] System Ready!\n")
print("=" * 50)


# ==========================================
# 🚀 THE PIPELINE FUNCTION
# ==========================================
def verify_social_post(raw_post):
    print(f"📥 RAW INPUT: {raw_post}")

    # --- STEP 1: CLAIM EXTRACTION (Gemini API) ---
    print("\n⏳ Extracting core claim using AI...")
    prompt = f"""
    You are an expert fact-checker. Extract ONLY the single verifiable factual claim from the text below. 
    Do not include opinions, emotions, or extra words.
    Text: '{raw_post}'
    """

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    clean_claim = response.text.strip()
    print(f"✂️ CLEAN CLAIM: {clean_claim}")

    # --- STEP 2: RAG SEARCH (FAISS) ---
    print("\n🔍 Searching offline database...")
    query_vector = embed_model.encode([clean_claim])
    distances, indices = faiss_index.search(query_vector, 1)

    best_match_index = indices[0][0]
    best_match_data = corpus_data[best_match_index]
    similarity_score = distances[0][0]

    # --- STEP 3: FINAL OUTPUT (Threshold Logic) ---
    print("\n" + "=" * 50)
    print(" 🛡️ FINAL VERIFICATION REPORT 🛡️")
    print("=" * 50)

    if similarity_score > 0.8:  # Threshold for bad match
        print("Verdict:      🟡 UNCERTAIN (No verified data found)")
        print("Reason:       The claim does not match our verified ground-truth database.")
    else:
        # Map the text verdict to a color icon
        icon = "🔴" if "false" in best_match_data['verdict'].lower() else "🟢"
        if "half" in best_match_data['verdict'].lower(): icon = "🟠"

        print(f"Verdict:      {icon} {best_match_data['verdict'].upper()}")
        print(f"Matched Fact: {best_match_data['original_claim']}")
        print(f"Source:       {best_match_data['source']}")

    print("=" * 50 + "\n")


# ==========================================
# 🧪 TEST IT OUT
# ==========================================

# Test Case 1: A crazy emotional tweet with a true fact hiding inside
fake_tweet_1 = "OMG this is crazy! Are you telling me that hard working Americans literally got a $500 wage increase in 2025? The media is lying to us!!"
verify_social_post(fake_tweet_1)

# Test Case 2: A totally random fake claim not in our database
fake_tweet_2 = "Did you hear? The government just passed a secret bill to tax MSME loans at 45%!!! Wake up people!"
verify_social_post(fake_tweet_2)