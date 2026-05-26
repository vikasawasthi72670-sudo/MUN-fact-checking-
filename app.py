import streamlit as st
import json
import faiss
from google import genai
from sentence_transformers import SentenceTransformer

# ==========================================
# ⚙️ APP CONFIGURATION
# ==========================================
API_KEY = "AIzaSyAUvy95grTxS6rAkz3etMvoqoUV6uGlZio"  # Add your Gemini API key here
JSON_DATABASE_PATH = "economy_claims.json"

st.set_page_config(page_title="Viral Claim Radar", page_icon="📡")


# ==========================================
# 🧠 SMART CACHING (Loads models only once)
# ==========================================
@st.cache_resource
def load_ai_models():
    client = genai.Client(api_key=API_KEY)
    embed_model = SentenceTransformer('all-MiniLM-L6-v2')
    return client, embed_model


@st.cache_resource
def load_database(_embed_model):
    try:
        with open(JSON_DATABASE_PATH, 'r', encoding='utf-8') as f:
            corpus_data = json.load(f)
    except FileNotFoundError:
        st.error(f"❌ Error: Database '{JSON_DATABASE_PATH}' not found.")
        st.stop()

    verified_claims = [item['original_claim'] for item in corpus_data]
    claim_vectors = _embed_model.encode(verified_claims)
    faiss_index = faiss.IndexFlatL2(claim_vectors.shape[1])
    faiss_index.add(claim_vectors)
    return corpus_data, faiss_index


# Load everything into memory quietly
client, embed_model = load_ai_models()
corpus_data, faiss_index = load_database(embed_model)

# ==========================================
# 🖥️ THE USER INTERFACE
# ==========================================
st.title("📡 Viral Claim Radar")
st.markdown("**AI-Powered Fact-Checking for Social Media Feeds**")
st.markdown("---")

# The Input Box
raw_post = st.text_area("Paste a suspicious tweet or WhatsApp message here:", height=150)

# The Submit Button
if st.button("🔍 Verify Claim"):
    if raw_post:
        with st.spinner("Extracting core claim using AI..."):
            # 1. Claim Extraction
            prompt = f"Extract ONLY the single verifiable factual claim from the text below. Text: '{raw_post}'"
            response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
            clean_claim = response.text.strip()

            st.info(f"**Extracted Factual Claim:** {clean_claim}")

        with st.spinner("Searching verified database..."):
            # 2. RAG Search
            query_vector = embed_model.encode([clean_claim])
            distances, indices = faiss_index.search(query_vector, 1)

            best_match_data = corpus_data[indices[0][0]]
            similarity_score = distances[0][0]

            # 3. Display Results beautifully
            st.markdown("### Verification Result")

            if similarity_score > 0.8:
                st.warning("🟡 **UNCERTAIN (No verified data found)**")
                st.write("We couldn't find a close match for this claim in our database.")
            else:
                verdict = best_match_data['verdict'].lower()
                if "false" in verdict or "pants on fire" in verdict:
                    st.error(f"🔴 **REFUTED ({best_match_data['verdict'].upper()})**")
                elif "half" in verdict:
                    st.warning(f"🟠 **HALF-TRUE ({best_match_data['verdict'].upper()})**")
                else:
                    st.success(f"🟢 **SUPPORTED ({best_match_data['verdict'].upper()})**")

                st.write(f"**Verified Fact:** {best_match_data['original_claim']}")
                st.markdown(f"[Read full evidence source here]({best_match_data['source']})")
    else:
        st.error("Please paste some text first!")