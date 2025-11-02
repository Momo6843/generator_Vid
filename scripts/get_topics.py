import csv, random, os
from pathlib import Path
DATA_DIR = Path(__file__).resolve().parents[1] / 'data'
TOPICS_CSV = DATA_DIR / 'topics.csv'
def fetch_topics(mode='auto'):
    if mode == 'manual' and TOPICS_CSV.exists():
        with open(TOPICS_CSV, encoding='utf-8') as f:
            rows = [r for r in csv.DictReader(f)]
            if rows:
                return random.choice(rows)
    samples = [
        {'title': '5 astuces pour mieux dormir', 'source': 'auto'},
        {'title': 'Comment économiser 200€ par mois', 'source': 'auto'},
        {'title': 'Nouvelles fonctionnalités iPhone 2025', 'source': 'auto'}
    ]
    return random.choice(samples)
