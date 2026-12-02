"""Render the real published catalog locally; never publish this QA snapshot."""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_site import load_categories
from src.render import render_comparison
from scripts.baby_marketplace import render_segment_pairs

if __name__ == '__main__':
    payload = json.load(sys.stdin)
    categories = load_categories()
    category = categories['diapers']
    segment = next(s for s in category['segments'] if s['id'] == 'pants-m')
    updated = datetime.fromisoformat(payload['generated_at'])
    # QA only: re-render existing verified public offers without API calls or publication.
    pairs = {p['jan']: p for p in payload.get('marketplace_pairs', [])}
    marketplace = render_segment_pairs('m', updated, collect=lambda *,spec: pairs.get(spec.jan))
    print(render_comparison(categories, 'diapers', category, segment, payload['products'],
                            updated, marketplace_html=marketplace))
