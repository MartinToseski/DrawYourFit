"""
Django management command to scrape products from fashion retailers
Usage: python manage.py scrape_products --retailer ShopStyle --urls https://example.com/product1 https://example.com/product2
       python manage.py scrape_products --retailer ShopStyle --file urls.txt
"""

from django.core.management.base import BaseCommand, CommandError
import logging

from api_app.scraper_integration import (
    ScraperDatabaseIntegration,
)
from backend_api.scraper_service import ScraperFactory
import backend_api.scraper_implementations  # noqa: F401 - registers scraper classes

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape fashion products from retailers and save to database'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--retailer',
            type=str,
            required=True,
            help='Retailer name (e.g., ShopStyle, ZARA, H&M)'
        )
        
        parser.add_argument(
            '--urls',
            type=str,
            nargs='+',
            help='Product URLs to scrape'
        )
        
        parser.add_argument(
            '--file',
            type=str,
            help='File containing URLs (one per line)'
        )
        
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )
        
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Run without saving to database'
        )
    
    def handle(self, *args, **options):
        retailer = options['retailer'].upper()
        verbose = options['verbose']
        dry_run = options['dry_run']
        
        # Check if retailer is available
        available = ScraperFactory.get_available_retailers()
        if retailer.lower() not in available:
            self.stdout.write(
                self.style.ERROR(
                    f"Retailer '{retailer}' not available. "
                    f"Available: {', '.join(available)}"
                )
            )
            raise CommandError(f"Unknown retailer: {retailer}")
        
        # Set logging level
        if verbose:
            logging.getLogger('backend_api').setLevel(logging.DEBUG)
        
        # Collect URLs
        urls = self._collect_urls(options)
        
        if not urls:
            self.stdout.write(
                self.style.ERROR("No URLs provided. Use --urls or --file")
            )
            raise CommandError("No URLs to scrape")
        
        self.stdout.write(
            self.style.SUCCESS(f"Scraping {len(urls)} products from {retailer}...")
        )s
        
        # Perform scraping
        integration = ScraperDatabaseIntegration()
        
        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN MODE - No products will be saved"))
            self._dry_run_scrape(integration, retailer, urls)
        else:
            results = integration.scrape_and_save_batch(retailer, urls)
            self._display_results(results)
    
    def _collect_urls(self, options) -> list:
        """Collect URLs from various sources"""
        urls = []
        
        if options['urls']:
            urls.extend(options['urls'])
        
        if options['file']:
            try:
                with open(options['file'], 'r') as f:
                    for line in f:
                        cleaned = line.strip()
                        if not cleaned or cleaned.startswith('#'):
                            continue
                        urls.append(cleaned)
            except FileNotFoundError:
                self.stdout.write(
                    self.style.ERROR(f"File not found: {options['file']}")
                )
                raise CommandError(f"File not found: {options['file']}")

        # Preserve order but avoid duplicate scrapes.
        urls = list(dict.fromkeys(urls))
        
        return urls
    
    def _dry_run_scrape(self, integration, retailer: str, urls: list):
        """Perform scraping without saving to database"""
        results = integration.scraper_service.scrape_products_batch(retailer, urls)
        
        successful = 0
        failed = 0
        
        for url, product in results.items():
            if product:
                is_valid, errors = product.validate_all()
                if is_valid:
                    self.stdout.write(
                        self.style.SUCCESS(f"✓ {product.name} ({product.brand})")
                    )
                    successful += 1
                else:
                    self.stdout.write(
                        self.style.WARNING(f"✗ {url} - Validation failed: {errors}")
                    )
                    failed += 1
            else:
                self.stdout.write(
                    self.style.ERROR(f"✗ Failed to scrape: {url}")
                )
                failed += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f"\nDry run complete: {successful} valid, {failed} failed"
            )
        )
    
    def _display_results(self, results: dict):
        """Display scraping results"""
        successful = len(results['successful'])
        failed = len(results['failed'])
        total = results['total']
        
        self.stdout.write(
            self.style.SUCCESS(
                f"\nScraping complete!"
            )
        )
        
        self.stdout.write(f"Total attempted: {total}")
        self.stdout.write(
            self.style.SUCCESS(f"Successfully saved: {successful}")
        )
        
        if failed > 0:
            self.stdout.write(
                self.style.ERROR(f"Failed: {failed}")
            )
            
            if failed <= 10:
                self.stdout.write("\nFailed URLs:")
                for url in results['failed']:
                    self.stdout.write(f"  - {url}")
        
        success_rate = (successful / total * 100) if total > 0 else 0
        self.stdout.write(
            self.style.SUCCESS(f"Success rate: {success_rate:.1f}%")
        )
