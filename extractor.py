from google import genai

print("Connecting to Google's Cloud AI...")

# 1. Connect your API Key (Replace with your actual key)
client = genai.Client(api_key="AIzaSyAUvy95grTxS6rAkz3etMvoqoUV6uGlZio")

messy_tweet = "OMG I can't believe this corrupt system! I just read a report that the national debt increased by 10% this year!!! We are completely doomed."

# 2. The Prompt
prompt = f"""
You are an expert fact-checker. Extract ONLY the single verifiable factual claim from the text below. 
Do not include opinions, emotions, or extra words.

Text: '{messy_tweet}'
"""

print("Sending text to API for extraction...")

# 3. Get the response using the NEW SDK format and the latest fast model
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt
)

print("\n--- AI EXTRACTION RESULTS ---")
print(f"Raw Input:  {messy_tweet}")
print(f"Clean Fact: {response.text.strip()}")