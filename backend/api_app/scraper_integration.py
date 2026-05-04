"""
Django Integration for Web Scraper Service - KAN-27
Handles saving scraped products to PostgreSQL database using existing models
"""

import logging
from typing import List, Optional
from django.db import transaction, IntegrityError

from api_app.models import Product, Size, Colour
from backend_api.scraper_service import (
    ScrapedProduct,
    ProductScraperService,
)

logger = logging.getLogger(__name__)


class ScraperDatabaseIntegration:
    """
    Integration layer between scraper service and Django ORM
    Handles converting ScrapedProduct to database models and persisting data
    """
    
    def __init__(self):
        self.scraper_service = ProductScraperService()
    
    def scrape_and_save_product(
        self,
        retailer: str,
        product_url: str
    ) -> Optional[Product]:
        """
        Scrape a product and save it to the database
        
        Returns: Product instance if successful, None if failed
        """
        # Scrape the product
        scraped_product = self.scraper_service.scrape_product_with_retry(
            retailer=retailer,
            product_url=product_url,
            max_attempts=3
        )
        
        if scraped_product is None:
            logger.error(f"Failed to scrape product from {product_url}")
            return None
        
        # Validate scraped data
        is_valid, errors = scraped_product.validate_all()
        if not is_valid:
            logger.error(f"Scraped product validation failed: {errors}")
            return None
        
        # Save to database
        try:
            product = self._save_product_to_db(scraped_product)
            logger.info(f"Successfully saved product: {product.product_name}")
            return product
        except Exception as e:
            logger.error(f"Failed to save product to database: {e}")
            return None
    
    def scrape_and_save_batch(
        self,
        retailer: str,
        product_urls: List[str]
    ) -> dict:
        """
        Scrape multiple products and save to database
        
        Returns: {
            'successful': [Product instances],
            'failed': [URLs that failed],
            'total': total number attempted
        }
        """
        results = {
            'successful': [],
            'failed': [],
            'total': len(product_urls)
        }
        
        scraped_products = self.scraper_service.scrape_products_batch(
            retailer=retailer,
            product_urls=product_urls
        )
        
        for url, scraped_product in scraped_products.items():
            if scraped_product is None:
                results['failed'].append(url)
                continue
            
            # Validate
            is_valid, errors = scraped_product.validate_all()
            if not is_valid:
                logger.warning(f"Validation failed for {url}: {errors}")
                results['failed'].append(url)
                continue
            
            # Save to database
            try:
                product = self._save_product_to_db(scraped_product)
                results['successful'].append(product)
            except Exception as e:
                logger.error(f"Failed to save {url}: {e}")
                results['failed'].append(url)
        
        logger.info(
            f"Batch scraping completed: {len(results['successful'])} successful, "
            f"{len(results['failed'])} failed"
        )
        
        return results
    
    @transaction.atomic
    def _save_product_to_db(self, scraped_product: ScrapedProduct) -> Product:
        """
        AC1: Save scraped fields to database using existing Django models
        
        Saves to:
        - Product table (name, brand, clothing_type, price, image_url, etc.)
        - Size table (available sizes)
        - Colour table (available colours)
        
        Raises: IntegrityError if product URL already exists
        """
        
        # Create or get product
        product, created = Product.objects.get_or_create(
            product_url=scraped_product.product_url,
            defaults={
                'brand': scraped_product.brand,
                'product_name': scraped_product.name,
                'garment_type': scraped_product.clothing_type.value,
                'garment_subtype': scraped_product.garment_subtype,
                'gender': scraped_product.gender.value,
                'material': scraped_product.material or 'Unknown',
                'price_amount': scraped_product.price.amount,
                'price_currency': scraped_product.price.currency,
                'sale_amount': scraped_product.price.sale_amount,
                'retailer': scraped_product.retailer,
                'image_url': scraped_product.image_url,
            }
        )
        
        if not created:
            logger.info(f"Product already exists: {product.product_name}")
            return product
        
        # Save available sizes
        for size in scraped_product.available_sizes:
            Size.objects.create(
                product=product,
                size=size
            )
            logger.debug(f"Created size: {size}")
        
        # Save available colours
        for colour in scraped_product.available_colours:
            Colour.objects.create(
                product=product,
                name=colour.name,
                hex=colour.hex
            )
            logger.debug(f"Created colour: {colour.name}")
        
        logger.info(f"Saved product with {len(scraped_product.available_sizes)} sizes "
                   f"and {len(scraped_product.available_colours)} colours")
        
        return product
    
    def get_or_create_product_from_scrape(
        self,
        retailer: str,
        product_url: str
    ) -> tuple[Optional[Product], bool]:
        """
        Get or create product by scraping if it doesn't exist
        
        Returns: (Product instance, was_created)
        """
        # Check if product already exists
        try:
            product = Product.objects.get(product_url=product_url)
            logger.info(f"Product already in database: {product.product_name}")
            return product, False
        except Product.DoesNotExist:
            # Scrape and save new product
            product = self.scrape_and_save_product(retailer, product_url)
            if product:
                return product, True
            return None, False


class RetailerProductSync:
    """
    Periodic sync for products from multiple retailers
    Can be used with Celery or Django management commands
    """
    
    def __init__(self):
        self.integration = ScraperDatabaseIntegration()
        self.retailers = {
            'ZARA': [],
            'H&M': [],
            'Lyst': [],
            'ShopStyle': [],
        }
    
    def sync_retailer_products(
        self,
        retailer: str,
        product_urls: List[str]
    ) -> dict:
        """
        Synchronize products from a specific retailer
        
        Usage:
            sync = RetailerProductSync()
            result = sync.sync_retailer_products(
                'Lyst',
                ['https://www.lyst.com/products/shirt', ...]
            )
        """
        logger.info(f"Starting sync for {retailer}: {len(product_urls)} products")
        
        result = self.integration.scrape_and_save_batch(retailer, product_urls)
        
        logger.info(
            f"Sync complete for {retailer}: "
            f"{len(result['successful'])} saved, {len(result['failed'])} failed"
        )
        
        return result
    
    def sync_all_retailers(self, product_urls_by_retailer: dict) -> dict:
        """
        Sync products from multiple retailers
        
        Args:
            product_urls_by_retailer: {
                'Lyst': ['url1', 'url2', ...],
                'ShopStyle': ['url3', 'url4', ...],
                ...
            }
        
        Returns: Summary of all syncs
        """
        all_results = {}
        
        for retailer, urls in product_urls_by_retailer.items():
            if not urls:
                continue
            
            logger.info(f"Syncing {len(urls)} products from {retailer}")
            result = self.sync_retailer_products(retailer, urls)
            all_results[retailer] = result
        
        return all_results
    
    def get_sync_summary(self, results: dict) -> dict:
        """
        Generate summary of sync results
        """
        total_attempted = 0
        total_successful = 0
        total_failed = 0
        
        for retailer, result in results.items():
            total_attempted += result['total']
            total_successful += len(result['successful'])
            total_failed += len(result['failed'])
        
        return {
            'total_attempted': total_attempted,
            'total_successful': total_successful,
            'total_failed': total_failed,
            'success_rate': (total_successful / total_attempted * 100) if total_attempted > 0 else 0,
            'details_by_retailer': results
        }


# Management command to sync products
# Usage: python manage.py scrape_products --retailer Lyst --urls url1 url2 url3

def scrape_and_save_products(
    retailer: str,
    product_urls: List[str],
    verbose: bool = False
) -> dict:
    """
    Utility function for scraping and saving products
    Can be called from management commands, API endpoints, or Celery tasks
    """
    if verbose:
        logger.setLevel(logging.DEBUG)
    
    integration = ScraperDatabaseIntegration()
    return integration.scrape_and_save_batch(retailer, product_urls)
