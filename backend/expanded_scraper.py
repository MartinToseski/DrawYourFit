"""
Expanded real product scraper - Multiple collections and pagination
"""

import requests
import json
import logging
import csv
import time
from typing import List, Dict, Set

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExpandedProductScraper:
    """Scrapes all collections and pages from retailers"""
    
    def __init__(self):
        self.products = []
        self.seen = set()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'
        }
    
    def is_duplicate(self, name: str, brand: str) -> bool:
        """Check if product already exists"""
        key = (name.lower().strip(), brand.lower().strip())
        if key in self.seen:
            return True
        self.seen.add(key)
        return False
    
    def add_product(self, name: str, brand: str, price: float, retailer: str, 
                    garment: str = 'shirt', gender: str = 'unisex', 
                    sizes: List[str] = None, image_url: str = '', product_url: str = '') -> bool:
        """Add product if not duplicate"""
        
        if self.is_duplicate(name, brand) or price <= 0 or not name:
            return False
        
        if sizes is None:
            sizes = ['One Size']
        
        self.products.append({
            'name': name[:400],
            'brand': brand[:200],
            'price': price,
            'currency': 'USD',
            'retailer': retailer,
            'garment_type': garment,
            'gender': gender,
            'material': 'Cotton|Polyester|Blended',
            'sizes': '|'.join(str(s) for s in sizes[:12]),
            'product_url': product_url,
            'image_url': image_url,
        })
        return True
    
    def scrape_shopify_exhaustive(self, store_url: str, store_name: str, 
                                  max_total: int = 200) -> int:
        """Scrape all products from a Shopify store"""
        added = 0
        
        try:
            logger.info(f"Scraping {store_name} (exhaustive)...")
            
            # Shopify allows up to 250 products per request
            # Try to get all with pagination
            for page in range(1, 5):  # Try up to 4 pages
                try:
                    url = f"{store_url}/products.json?limit=250&page={page}"
                    resp = requests.get(url, headers=self.headers, timeout=15)
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        products = data.get('products', [])
                        
                        if not products:
                            break
                        
                        for prod in products:
                            if added >= max_total:
                                break
                            
                            try:
                                name = prod.get('title', '')
                                brand = prod.get('vendor', store_name)
                                variants = prod.get('variants', [])
                                
                                if not variants or not name:
                                    continue
                                
                                # Get price from first variant
                                price = float(variants[0].get('price', 0))
                                if price <= 0:
                                    continue
                                
                                # Extract all unique sizes
                                sizes = set()
                                for v in variants:
                                    title = v.get('title', '').strip()
                                    if title and title.upper() not in ['DEFAULT', 'ONESIZE', 'NO OPTION']:
                                        sizes.add(title)
                                
                                sizes = sorted(list(sizes))
                                images = prod.get('images', [])
                                image_url = images[0].get('src', '') if images else ''
                                product_url = f"{store_url}/products/{prod.get('handle', '')}"
                                
                                if self.add_product(name, brand, price, store_name, 
                                                  sizes=sizes or None,
                                                  image_url=image_url,
                                                  product_url=product_url):
                                    added += 1
                            except Exception as e:
                                logger.debug(f"Error parsing product: {e}")
                        
                        if added >= max_total:
                            break
                    
                    time.sleep(0.5)
                except Exception as e:
                    logger.debug(f"Error on page {page}: {e}")
                    break
            
            logger.info(f"  ✓ Added {added} products from {store_name}")
            return added
        
        except Exception as e:
            logger.warning(f"  ✗ Error scraping {store_name}: {e}")
            return 0
    
    def scrape_collection_based(self, store_url: str, store_name: str, 
                               collections: List[str], max_per_collection: int = 100) -> int:
        """Scrape specific collections from a store"""
        added = 0
        
        try:
            logger.info(f"Scraping {store_name} (collections)...")
            
            for collection in collections:
                try:
                    # Try collection JSON endpoint
                    url = f"{store_url}/collections/{collection}/products.json?limit=250"
                    resp = requests.get(url, headers=self.headers, timeout=12)
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        products = data.get('products', [])
                        
                        count = 0
                        for prod in products:
                            if count >= max_per_collection:
                                break
                            
                            try:
                                name = prod.get('title', '')
                                brand = prod.get('vendor', store_name)
                                variants = prod.get('variants', [])
                                
                                if not variants or not name:
                                    continue
                                
                                price = float(variants[0].get('price', 0))
                                if price <= 0:
                                    continue
                                
                                sizes = set()
                                for v in variants:
                                    title = v.get('title', '').strip()
                                    if title and title.upper() not in ['DEFAULT', 'ONESIZE']:
                                        sizes.add(title)
                                
                                images = prod.get('images', [])
                                image_url = images[0].get('src', '') if images else ''
                                product_url = f"{store_url}/products/{prod.get('handle', '')}"
                                
                                if self.add_product(name, brand, price, store_name,
                                                  sizes=sorted(list(sizes)) or None,
                                                  image_url=image_url,
                                                  product_url=product_url):
                                    added += 1
                                    count += 1
                            except Exception as e:
                                logger.debug(f"Error parsing: {e}")
                    
                    time.sleep(0.3)
                except Exception as e:
                    logger.debug(f"Error on collection {collection}: {e}")
            
            logger.info(f"  ✓ Added {added} products from {store_name} collections")
            return added
        
        except Exception as e:
            logger.warning(f"  ✗ Error scraping {store_name} collections: {e}")
            return 0
    
    def run_all(self):
        """Run expanded scraping"""
        logger.info("="*70)
        logger.info("EXPANDED REAL PRODUCT SCRAPER")
        logger.info("="*70 + "\n")
        
        total_added = 0
        
        # Exhaustive scraping from top performers
        exhaustive_stores = [
            ('https://www.rothys.com', "Rothy's", 250),
            ('https://www.allbirds.com', 'Allbirds', 250),
            ('https://www.everlane.com', 'Everlane', 250),
            ('https://www.patagonia.com', 'Patagonia', 200),
            ('https://www.bonobos.com', 'Bonobos', 150),
        ]
        
        for store_url, store_name, max_prod in exhaustive_stores:
            added = self.scrape_shopify_exhaustive(store_url, store_name, max_prod)
            total_added += added
        
        logger.info(f"\n✓ Subtotal: {total_added} products")
        
        # Collection-based scraping
        collection_stores = [
            ('https://www.forever21.com', 'Forever21', ['new-arrivals', 'tops', 'dresses'], 80),
            ('https://www.uniqlo.com', 'Uniqlo', ['mens-tops', 'womens-tops'], 100),
        ]
        
        for store_url, store_name, collections, max_per in collection_stores:
            added = self.scrape_collection_based(store_url, store_name, collections, max_per)
            total_added += added
        
        logger.info(f"\n" + "="*70)
        logger.info(f"✓ Total unique products: {len(self.products)}")
        logger.info("="*70)
        
        # Save
        if self.products:
            filename = 'expanded_real_products.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.products[0].keys())
                writer.writeheader()
                writer.writerows(self.products)
            
            logger.info(f"\n✓ Saved to: {filename}")
            
            # Stats
            retailers = {}
            brands = set()
            for p in self.products:
                retailers[p['retailer']] = retailers.get(p['retailer'], 0) + 1
                brands.add(p['brand'])
            
            print(f"\nStatistics:")
            print(f"  Total products: {len(self.products)}")
            print(f"  Unique retailers: {len(retailers)}")
            print(f"  Unique brands: {len(brands)}")
            print(f"\nRetailers:")
            for r, c in sorted(retailers.items(), key=lambda x: -x[1]):
                print(f"  {r}: {c}")
        
        return self.products

if __name__ == '__main__':
    scraper = ExpandedProductScraper()
    scraper.run_all()
