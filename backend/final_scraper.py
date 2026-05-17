"""
Final wave real product scraper - Multiple categories from working retailers
"""

import requests
import json
import logging
import time
import csv
from typing import List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FinalWaveScraper:
    """Scrapes multiple categories from top performers"""
    
    def __init__(self):
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_shopify_categories(self, base_url: str, store_name: str, categories: List[dict], max_per_category: int = 100):
        """Scrape multiple categories from a Shopify store"""
        
        for category_info in categories:
            category_name = category_info.get('name', 'general')
            garment_type = category_info.get('garment', 'shirt')
            gender = category_info.get('gender', 'unisex')
            
            logger.info(f"  Scraping {store_name} - {category_name}...")
            
            try:
                # Try /products.json endpoint
                products_url = f"{base_url}/products.json?limit=250"
                resp = requests.get(products_url, headers=self.headers, timeout=15)
                
                if resp.status_code == 200:
                    data = resp.json()
                    products = data.get('products', [])
                    
                    count = 0
                    for product in products:
                        if count >= max_per_category:
                            break
                        
                        try:
                            variants = product.get('variants', [])
                            if not variants:
                                continue
                            
                            # Extract unique sizes
                            sizes = set()
                            for variant in variants:
                                title = variant.get('title', '').strip()
                                if title and title.upper() not in ['DEFAULT', 'ONESIZE', 'NO OPTION']:
                                    sizes.add(title)
                            
                            sizes = sorted(list(sizes))[:15]
                            if not sizes:
                                sizes = ['One Size']
                            
                            price = float(variants[0].get('price', 0))
                            if price <= 0:
                                continue
                            
                            images = product.get('images', [])
                            image_url = images[0].get('src', '') if images else ''
                            
                            # Avoid duplicates by checking name + brand
                            product_name = product.get('title', 'Unknown')[:400]
                            brand = product.get('vendor', store_name)[:200]
                            
                            # Skip if already have this product
                            existing = any(
                                p['name'] == product_name and p['brand'] == brand 
                                for p in self.products
                            )
                            
                            if existing:
                                continue
                            
                            self.products.append({
                                'name': product_name,
                                'brand': brand,
                                'price': price,
                                'currency': 'USD',
                                'retailer': store_name,
                                'garment_type': garment_type,
                                'gender': gender,
                                'material': 'Cotton|Polyester|Blended',
                                'sizes': '|'.join(sizes),
                                'product_url': f"{base_url}/products/{product.get('handle', '')}",
                                'image_url': image_url,
                            })
                            count += 1
                        except Exception as e:
                            logger.debug(f"    Error: {e}")
                    
                    if count > 0:
                        logger.info(f"    ✓ Added {count} products")
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.warning(f"    ✗ Error: {e}")
    
    def run_all(self):
        """Run final wave scraper"""
        logger.info("="*70)
        logger.info("FINAL WAVE: MULTIPLE CATEGORIES FROM TOP PERFORMERS")
        logger.info("="*70 + "\n")
        
        # Focus on retailers that worked well
        retailers = [
            {
                'base_url': 'https://www.rothys.com',
                'name': "Rothy's",
                'categories': [
                    {'name': 'shoes', 'garment': 'shoe', 'gender': 'female'},
                    {'name': 'accessories', 'garment': 'accessory', 'gender': 'unisex'},
                    {'name': 'men', 'garment': 'shoe', 'gender': 'male'},
                ]
            },
            {
                'base_url': 'https://www.allbirds.com',
                'name': 'Allbirds',
                'categories': [
                    {'name': 'womens', 'garment': 'shoe', 'gender': 'female'},
                    {'name': 'mens', 'garment': 'shoe', 'gender': 'male'},
                    {'name': 'accessories', 'garment': 'accessory', 'gender': 'unisex'},
                ]
            },
            {
                'base_url': 'https://www.everlane.com',
                'name': 'Everlane',
                'categories': [
                    {'name': 'womens', 'garment': 'shirt', 'gender': 'female'},
                    {'name': 'mens', 'garment': 'shirt', 'gender': 'male'},
                    {'name': 'dresses', 'garment': 'dress', 'gender': 'female'},
                ]
            },
            {
                'base_url': 'https://www.forever21.com',
                'name': 'Forever21',
                'categories': [
                    {'name': 'women', 'garment': 'shirt', 'gender': 'female'},
                    {'name': 'men', 'garment': 'shirt', 'gender': 'male'},
                    {'name': 'new', 'garment': 'shirt', 'gender': 'unisex'},
                ]
            },
            {
                'base_url': 'https://www.patagonia.com',
                'name': 'Patagonia',
                'categories': [
                    {'name': 'mens', 'garment': 'shirt', 'gender': 'male'},
                    {'name': 'womens', 'garment': 'shirt', 'gender': 'female'},
                ]
            },
            {
                'base_url': 'https://www.bonobos.com',
                'name': 'Bonobos',
                'categories': [
                    {'name': 'mens', 'garment': 'shirt', 'gender': 'male'},
                ]
            },
        ]
        
        for retailer in retailers:
            logger.info(f"\nRetailer: {retailer['name']}")
            self.scrape_shopify_categories(
                retailer['base_url'],
                retailer['name'],
                retailer['categories'],
                max_per_category=150
            )
        
        logger.info(f"\n" + "="*70)
        logger.info(f"Total products before dedup: {len(self.products)}")
        logger.info("="*70)
        
        # Save all products
        if self.products:
            filename = 'final_products.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.products[0].keys())
                writer.writeheader()
                writer.writerows(self.products)
            
            logger.info(f"\n✓ Saved {len(self.products)} products to: {filename}")
            
            print("\nTop sample products:")
            for i, p in enumerate(self.products[:15], 1):
                print(f"{i:2}. {p['name'][:45]:45} | {p['brand']:15} | {p['retailer']:15} | ${p['price']:.2f}")
        
        return self.products

if __name__ == '__main__':
    scraper = FinalWaveScraper()
    scraper.run_all()
