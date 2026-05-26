import streamlit as st
from google import genai
from google.genai import types
import datetime
import csv
import os

# ==========================================
# ⚙️ APP CONFIGURATION
# ==========================================
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("API Key is missing! Please check your .env file.")
    st.stop()

# 2. Yeh dono lines waisi ki waisi rahengi!
LOG_FILE = "system_audit_logs.csv"
st.set_page_config(page_title="Live OSINT Radar", page_icon="🏛️", layout="centered")

@st.cache_resource
def load_client():
    return genai.Client(api_key=API_KEY)


client = load_client()


def write_secure_log(claim, status):
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["ISO_Timestamp", "Search_Query", "System_Status"])
        writer.writerow([datetime.datetime.now().isoformat(), claim, status])


# ==========================================
# 🖥️ THE USER INTERFACE
# ==========================================
st.title("🏛️ Live OSINT Radar: Lok Sabha Edition")
st.markdown("**Real-Time Fact-Checking with Direct Official Links (No 404 Redirects)**")
st.markdown("---")

raw_post = st.text_area("Enter a policy claim, macroeconomic statistic, or debate point:", height=150,
                        placeholder="e.g., RBI monetary policy repo rate")

if st.button("🔍 Verify via Official Sources"):
    if raw_post:
        with st.spinner("Connecting securely to Google Search API... Scanning all Ministries..."):

            # Strict Prompt: AI ko strictly mana kiya hai text me links daalne se
            prompt = f"""
            You are a strict intelligence analyst for the Indian Lok Sabha.
            Claim: '{raw_post}'

            Use the Google Search tool to verify this. 
            CRITICAL INSTRUCTION: You MUST prioritize searching exclusively within these highly trusted domains. Use 'site:' operators to force the search engine to look here first:

            1. Government Press & Releases: site:pib.gov.in, site:india.gov.in
            2. Parliament & Bills: site:prsindia.org, site:sansad.in, site:loksabha.nic.in, site:rajyasabha.nic.in
            3. Economy, Finance & Data: site:rbi.org.in, site:finmin.nic.in, site:mospi.gov.in, site:data.gov.in, site:niti.gov.in
            4. Foreign Affairs & Defence: site:mea.gov.in, site:mod.gov.in
            5. Trusted News Agencies: site:pti.in, site:thehindu.com, site:indianexpress.com

            Format EXACTLY like this:

            ### 🛡️ VERDICT: [SUPPORTED / REFUTED / HALF-TRUE / UNCERTAIN]

            **The Ground Truth:**
            (2-3 bullet points with exact numbers/dates based strictly on the official data found.)

            CRITICAL: DO NOT include any URLs, markdown links, or raw links inside your text response. The system will extract the clean original URLs automatically.
            """

            try:
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        tools=[{"google_search": {}}],
                        temperature=0.1
                    )
                )

                # 1. AI ka clean text analysis display karein
                st.success("Official Verification Complete!")
                st.markdown(response.text)

                # 2. Hidden Metadata se original, direct links nikaalein
                st.markdown("---")
                st.markdown("### 🔗 Direct Official Proofs (Clickable & Secure):")

                try:
                    grounding_metadata = response.candidates[0].grounding_metadata
                    if grounding_metadata and hasattr(grounding_metadata, 'grounding_chunks'):
                        chunks = grounding_metadata.grounding_chunks
                        seen_urls = set()
                        valid_links_found = False

                        for chunk in chunks:
                            if hasattr(chunk, 'web') and chunk.web:
                                title = chunk.web.title if chunk.web.title else "Official Document Source"
                                url = chunk.web.uri

                                # Sirf real external web links uthayein aur duplicates remove karein
                                if url and url not in seen_urls and url.startswith("http"):
                                    seen_urls.add(url)
                                    st.markdown(f"- **[{title}]({url})**")
                                    valid_links_found = True

                        if not valid_links_found:
                            st.info("No direct official links were captured for this specific query.")
                    else:
                        st.info("No search metadata captured.")
                except Exception as meta_err:
                    st.warning("Metadata parsing skipped. Direct links unavailable.")

                write_secure_log(raw_post, "SUCCESS")

            except Exception as e:
                st.error(f"An error occurred: {e}")
                write_secure_log(raw_post, f"FAILED: {str(e)}")
    else:
        st.error("Please enter a claim!")