from django.core.management.base import BaseCommand
from pathlib import Path
import requests
import json


class Command(BaseCommand):
    help = 'Simple scraper that fetches sample posts and saves to data.json'

    def handle(self, *args, **options):
        self.stdout.write('Starting scraper...')
        try:
            resp = requests.get('https://jsonplaceholder.typicode.com/posts')
            resp.raise_for_status()
            data = resp.json()

            base = Path(__file__).resolve().parent.parent.parent.parent
            out_file = base / 'data.json'
            with out_file.open('w', encoding='utf-8') as f:
                json.dump({'scraped': data}, f, ensure_ascii=False, indent=2)

            self.stdout.write(self.style.SUCCESS(f'Successfully wrote {len(data)} items to {out_file}'))
        except Exception as e:
            self.stderr.write(str(e))
            raise
