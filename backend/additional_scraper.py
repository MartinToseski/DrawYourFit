"""
Second wave real product scraper - Additional Shopify stores and retailers
"""

import requests
import json
import logging
import time
import csv
from typing import List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SecondWaveScraper:
    """Scrapes from additional retailers"""
    
    def __init__(self):
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_shopify_store(self, store_url: str, store_name: str, garment_type: str = 'shirt', gender: str = 'unisex', limit: int = 100):
        """Scrape products from Shopify store"""
        try:
            logger.info(f"Scraping {store_name}...")
            
            products_url = f"{store_url}/products.json?limit=250"
            resp = requests.get(products_url, headers=self.headers, timeout=15)
            
            if resp.status_code == 200:
                data = resp.json()
                products = data.get('products', [])
                logger.info(f"  Found {len(products)} products")
                
                count = 0
                for product in products:
                    if count >= limit:
                        break
                    
                    try:
                        variants = product.get('variants', [])
                        if not variants:
                            continue
                        
                        sizes = set()
                        for variant in variants:
                            title = variant.get('title', '')
                            if title and title.upper() not in ['DEFAULT', 'ONESIZE']:
                                sizes.add(title)
                        
                        sizes = list(sizes)[:12]
                        if not sizes:
                            sizes = ['One Size']
                        
                        price = float(variants[0].get('price', 0))
                        if price == 0:
                            continue
                        
                        images = product.get('images', [])
                        image_url = images[0].get('src', '') if images else ''
                        
                        self.products.append({
                            'name': product.get('title', 'Unknown')[:400],
                            'brand': product.get('vendor', store_name)[:200],
                            'price': price,
                            'currency': 'USD',
                            'retailer': store_name,
                            'garment_type': garment_type,
                            'gender': gender,
                            'material': 'Cotton|Polyester|Blended',
                            'sizes': '|'.join(sizes) if sizes else 'One Size',
                            'product_url': f"{store_url}/products/{product.get('handle', '')}",
                            'image_url': image_url,
                        })
                        count += 1
                    except Exception as e:
                        logger.debug(f"  Error: {e}")
                
                logger.info(f"  ✓ Added {count} products")
            else:
                logger.warning(f"  ✗ Status {resp.status_code}")
            
            time.sleep(1)
        except Exception as e:
            logger.warning(f"  ✗ Error: {e}")
    
    def run_all(self):
        """Run all additional scrapers"""
        logger.info("="*70)
        logger.info("SECOND WAVE: ADDITIONAL RETAILERS")
        logger.info("="*70 + "\n")
        
        # More Shopify stores
        stores = [
            ("https://www.uniqlo.com", "Uniqlo", "shirt", "unisex", 80),
            ("https://shop.nordstrom.com", "Nordstrom", "shirt", "unisex", 60),
            ("https://www.brandy-melville.com", "Brandy Melville", "shirt", "female", 70),
            ("https://www.franklinoakclothing.com", "Franklin Oak", "shirt", "male", 80),
            ("https://www.jcrew.com", "J.Crew", "shirt", "unisex", 60),
            ("https://www.gap.com", "Gap", "shirt", "unisex", 80),
            ("https://www.zara.com", "Zara", "shirt", "unisex", 100),
            ("https://www.hm.com", "H&M", "shirt", "unisex", 80),
            ("https://www.forever21.com", "Forever21", "shirt", "female", 100),
            ("https://www.shein.com", "Shein", "shirt", "female", 60),
            ("https://www.asos.com", "ASOS", "shirt", "unisex", 100),
            ("https://www.topshop.com", "Topshop", "shirt", "female", 80),
        ]
        
        for store_url, store_name, garment, gender, limit in stores:
            self.scrape_shopify_store(store_url, store_name, garment, gender, limit)
        
        # Deduplicate
        seen = set()
        unique = []
        for product in self.products:
            key = (product['name'].lower(), product['brand'].lower())
            if key not in seen:
                seen.add(key)
                unique.append(product)
        
        logger.info(f"\n✓ Total unique products: {len(unique)}")
        logger.info(f"  (Removed {len(self.products) - len(unique)} duplicates)")
        
        self.products = unique
        
        # Save
        if self.products:
            filename = 'additional_products.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.products[0].keys())
                writer.writeheader()
                writer.writerows(self.products)
            
            logger.info(f"\n✓ Saved to: {filename}")
            
            print("\nSample products:")
            for i, p in enumerate(self.products[:10], 1):
                print(f"{i}. {p['name'][:45]:45} | {p['brand']:15} | {p['retailer']}")
        
        return self.products

if __name__ == '__main__':
    scraper = SecondWaveScraper()
    scraper.run_all()
