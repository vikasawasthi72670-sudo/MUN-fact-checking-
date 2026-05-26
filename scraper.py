import requests
from bs4 import BeautifulSoup
import json

# 1. The exact URL we are targeting (PolitiFact's Economy section)
url = 'https://www.politifact.com/factchecks/list/?category=economy'

print("Connecting to PolitiFact...")
# 2. Pretend to be a browser and download the webpage
headers = {'User-Agent': 'Mozilla/5.0'}
response = requests.get(url, headers=headers)

if response.status_code == 200:
    print("Successfully connected! Parsing data...")
    # 3. Hand the raw HTML to BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')

    corpus_data = []

    # 4. Find all the "statement cards" on the page
    articles = soup.find_all('article', class_='m-statement')

    for article in articles:
        try:
            # Extract the person who made the claim
            speaker = article.find('a', class_='m-statement__name').text.strip()

            # Extract the actual claim text
            claim = article.find('div', class_='m-statement__quote').text.strip()

            # Extract the verdict (True, False, Pants on Fire, etc.)
            # The verdict is usually stored in the 'alt' text of the meter image
            verdict_img = article.find('div', class_='m-statement__meter').find('img')
            verdict = verdict_img['alt'] if verdict_img else "Unknown"

            # Extract the link to the full article for the source
            link_tag = article.find('div', class_='m-statement__quote').find('a')
            source_url = "https://www.politifact.com" + link_tag['href']

            # Store it cleanly
            corpus_data.append({
                "speaker": speaker,
                "original_claim": claim,
                "verdict": verdict,
                "source": source_url
            })

        except Exception as e:
            # If one card is formatted weirdly, skip it and keep going
            continue

    # 5. Save our structured data to a JSON file
    with open('economy_claims.json', 'w', encoding='utf-8') as f:
        json.dump(corpus_data, f, indent=4)

    print(f"Success! Saved {len(corpus_data)} claims to 'economy_claims.json'.")

else:
    print(f"Failed to connect. Status code: {response.status_code}")