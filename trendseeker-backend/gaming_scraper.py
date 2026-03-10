import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from datetime import datetime
import logging
import time
import signal
import sys

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['news_database']
collection = db['headlines']

# Logging setup
logging.basicConfig(level=logging.INFO)

# Function to fetch and store data from all gaming sources
def fetch_and_store():
    scrape_ign()
    scrape_gamespot()
    scrape_kotaku()

def scrape_ign():
    url = 'https://www.ign.com/news'
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    try:
        response = requests.get(url, headers=headers)
    except requests.RequestException as e:
        logging.error(f"Failed to connect to IGN: {e}")
        return

    if response.status_code != 200:
        logging.error(f"Failed to retrieve IGN. Status code: {response.status_code}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')
    headlines = []

    for item in soup.select('a.item-body'):
        headline_el = item.select_one('span.item-title')
        if headline_el:
            headline_text = headline_el.get_text().strip()
            link = item.get('href', '')
            if headline_text and link:
                if not link.startswith('http'):
                    link = 'https://www.ign.com' + link
                if not collection.find_one({'headline': headline_text, 'source': 'IGN'}):
                    headlines.append({
                        'headline': headline_text,
                        'link': link,
                        'source': 'IGN',
                        'timestamp': datetime.now()
                    })

    if headlines:
        collection.insert_many(headlines)
        logging.info(f"Inserted {len(headlines)} headlines into MongoDB from IGN.")
    else:
        logging.warning("No new headlines found for IGN")

def scrape_gamespot():
    url = 'https://www.gamespot.com/news/'
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    try:
        response = requests.get(url, headers=headers)
    except requests.RequestException as e:
        logging.error(f"Failed to connect to GameSpot: {e}")
        return

    if response.status_code != 200:
        logging.error(f"Failed to retrieve GameSpot. Status code: {response.status_code}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')
    headlines = []

    for item in soup.select('a.card-item__link'):
        headline_el = item.select_one('h4, .card-item__title')
        if headline_el:
            headline_text = headline_el.get_text().strip()
            link = item.get('href', '')
            if headline_text and link:
                if not link.startswith('http'):
                    link = 'https://www.gamespot.com' + link
                if not collection.find_one({'headline': headline_text, 'source': 'GameSpot'}):
                    headlines.append({
                        'headline': headline_text,
                        'link': link,
                        'source': 'GameSpot',
                        'timestamp': datetime.now()
                    })

    if headlines:
        collection.insert_many(headlines)
        logging.info(f"Inserted {len(headlines)} headlines into MongoDB from GameSpot.")
    else:
        logging.warning("No new headlines found for GameSpot")

def scrape_kotaku():
    url = 'https://kotaku.com'
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    try:
        response = requests.get(url, headers=headers)
    except requests.RequestException as e:
        logging.error(f"Failed to connect to Kotaku: {e}")
        return

    if response.status_code != 200:
        logging.error(f"Failed to retrieve Kotaku. Status code: {response.status_code}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')
    headlines = []

    for item in soup.select('a h2, a h3, a h4'):
        headline_text = item.get_text().strip()
        link_el = item.find_parent('a')
        if link_el:
            link = link_el.get('href', '')
            if headline_text and link:
                if not link.startswith('http'):
                    link = 'https://kotaku.com' + link
                if not collection.find_one({'headline': headline_text, 'source': 'Kotaku'}):
                    headlines.append({
                        'headline': headline_text,
                        'link': link,
                        'source': 'Kotaku',
                        'timestamp': datetime.now()
                    })

    if headlines:
        collection.insert_many(headlines)
        logging.info(f"Inserted {len(headlines)} headlines into MongoDB from Kotaku.")
    else:
        logging.warning("No new headlines found for Kotaku")

# Signal handler to stop the script gracefully
def signal_handler(sig, frame):
    print('Stopping the gaming scraper...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    while True:
        fetch_and_store()
        time.sleep(10)
