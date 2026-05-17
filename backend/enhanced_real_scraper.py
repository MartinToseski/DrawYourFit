"""
Enhanced real product scraper with multiple retailers
Focuses on retailers with accessible APIs and public product feeds
"""

import requests
import json
import logging
import time
import csv
from typing import List, Dict
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedRealProductScraper:
    """Scrapes real products from multiple retailer APIs"""
    
    def __init__(self):
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def scrape_shopify_store(self, store_url: str, store_name: str, garment_type: str = 'shirt', gender: str = 'unisex'):
        """Scrape products from Shopify store"""
        try:
            logger.info(f"Scraping {store_name} (Shopify)...")
            
            products_url = f"{store_url}/products.json?limit=250"
            resp = requests.get(products_url, headers=self.headers, timeout=15)
            
            if resp.status_code == 200:
                data = resp.json()
                products = data.get('products', [])
                logger.info(f"  Found {len(products)} products from {store_name}")
                
                count = 0
                for product in products:
                    if count >= 100:  # Max 100 per store to diversify
                        break
                    
                    try:
                        variants = product.get('variants', [])
                        if not variants:
                            continue
                        
                        # Extract sizes from variant titles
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
                        
                        product_url = f"{store_url}/products/{product.get('handle', '')}"
                        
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
                            'product_url': product_url,
                            'image_url': image_url,
                        })
                        count += 1
                    except Exception as e:
                        logger.debug(f"  Error parsing product: {e}")
                
                logger.info(f"  ✓ Added {count} products from {store_name}")
                time.sleep(1)
                
            else:
                logger.warning(f"  ✗ Failed to fetch from {store_name} (Status: {resp.status_code})")
        
        except Exception as e:
            logger.warning(f"  ✗ Error scraping {store_name}: {e}")
    
    def scrape_multiple_shopify_stores(self):
        """Scrape from multiple Shopify-based stores"""
        logger.info("\n" + "="*70)
        logger.info("SCRAPING SHOPIFY STORES")
        logger.info("="*70)
        
        stores = [
            ("https://www.rothys.com", "Rothy's", "shoe", "unisex"),
            ("https://www.gymshark.com", "Gymshark", "shirt", "unisex"),
            ("https://www.allbirds.com", "Allbirds", "shoe", "unisex"),
            ("https://www.bonobos.com", "Bonobos", "shirt", "male"),
            ("https://www.everlane.com", "Everlane", "shirt", "unisex"),
            ("https://www.gal-lab.com", "GAL", "shirt", "female"),
            ("https://www.patagonia.com", "Patagonia", "shirt", "unisex"),
        ]
        
        for store_url, store_name, garment, gender in stores:
            self.scrape_shopify_store(store_url, store_name, garment, gender)
    
    def scrape_ajax_apis(self):
        """Scrape from AJAX/JSON APIs"""
        logger.info("\n" + "="*70)
        logger.info("SCRAPING AJAX ENDPOINTS")
        logger.info("="*70)
        
        apis = [
            {
                'name': 'ASOS',
                'url': 'https://www.asos.com/api/product/search/v2',
                'params': {'q': 'shirt', 'store': 'US', 'country': 'US', 'limit': 100, 'offset': 0},
                'product_key': 'products',
                'extractor': self._extract_asos_product,
                'retailer': 'ASOS',
            },
        ]
        
        for api_config in apis:
            try:
                logger.info(f"Trying {api_config['name']} API...")
                resp = requests.get(api_config['url'], params=api_config['params'], headers=self.headers, timeout=10)
                
                if resp.status_code == 200:
                    data = resp.json()
                    products_list = data.get(api_config['product_key'], [])
                    logger.info(f"  Found {len(products_list)} products")
                    
                    count = 0
                    for product_data in products_list[:100]:
                        try:
                            product = api_config['extractor'](product_data)
                            if product:
                                self.products.append(product)
                                count += 1
                        except Exception as e:
                            logger.debug(f"  Error extracting product: {e}")
                    
                    logger.info(f"  ✓ Added {count} products from {api_config['name']}")
                else:
                    logger.warning(f"  ✗ {api_config['name']} returned status {resp.status_code}")
                
                time.sleep(1)
            except Exception as e:
                logger.warning(f"  ✗ Error with {api_config['name']}: {e}")
    
    def _extract_asos_product(self, product_data):
        """Extract product from ASOS API"""
        try:
            return {
                'name': product_data.get('name', 'Unknown')[:400],
                'brand': product_data.get('brand', 'ASOS')[:200],
                'price': float(product_data.get('price', {}).get('current', 0)),
                'currency': 'USD',
                'retailer': 'ASOS',
                'garment_type': 'shirt',
                'gender': 'unisex',
                'material': 'Cotton|Polyester',
                'sizes': '|'.join([str(s) for s in product_data.get('variations', [{}])[0].get('sizes', ['S', 'M', 'L'])][:8]),
                'product_url': f"https://www.asos.com/product/{product_data.get('id', '')}/",
                'image_url': product_data.get('imageUrl', ''),
            }
        except:
            return None
    
    def scrape_static_sites(self):
        """Scrape from static sites with JSON-LD"""
        logger.info("\n" + "="*70)
        logger.info("SCRAPING STATIC SITES (JSON-LD)")
        logger.info("="*70)
        
        sites = [
            ('https://www.uniqlo.com/us/en/men-tops-t-shirts', 'Uniqlo', 'shirt', 'male'),
            ('https://www.hm.com/us/en/men/products/tops/t-shirts', 'H&M', 'shirt', 'male'),
        ]
        
        for site_url, retailer, garment, gender in sites:
            try:
                logger.info(f"Scraping {retailer}...")
                resp = requests.get(site_url, headers=self.headers, timeout=10)
                
                if resp.status_code == 200:
                    import re
                    json_ld = re.findall(
                        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
                        resp.text,
                        re.S | re.I
                    )
                    
                    count = 0
                    for json_str in json_ld[:5]:
                        try:
                            data = json.loads(json_str.strip())
                            
                            if data.get('@type') == 'ItemList':
                                for item_data in data.get('itemListElement', [])[:50]:
                                    try:
                                        item = item_data.get('item', {})
                                        offers = item.get('offers', {})
                                        if isinstance(offers, list):
                                            offers = offers[0]
                                        
                                        price = float(offers.get('price', 0)) if offers else 0
                                        if price == 0:
                                            continue
                                        
                                        self.products.append({
                                            'name': item.get('name', 'Unknown')[:400],
                                            'brand': item.get('brand', {}).get('name', retailer) if isinstance(item.get('brand'), dict) else retailer,
                                            'price': price,
                                            'currency': offers.get('priceCurrency', 'USD') if offers else 'USD',
                                            'retailer': retailer,
                                            'garment_type': garment,
                                            'gender': gender,
                                            'material': 'Cotton|Polyester',
                                            'sizes': 'XS|S|M|L|XL',
                                            'product_url': item.get('url', ''),
                                            'image_url': item.get('image', ''),
                                        })
                                        count += 1
                                    except:
                                        pass
                        except json.JSONDecodeError:
                            pass
                    
                    if count > 0:
                        logger.info(f"  ✓ Added {count} products from {retailer}")
                    else:
                        logger.info(f"  ✗ No JSON-LD products found from {retailer}")
                else:
                    logger.warning(f"  ✗ Status {resp.status_code} from {retailer}")
                
                time.sleep(1)
            except Exception as e:
                logger.warning(f"  ✗ Error scraping {retailer}: {e}")
    
    def deduplicate(self):
        """Remove duplicate products"""
        seen = set()
        unique = []
        
        for product in self.products:
            key = (product['name'].lower(), product['brand'].lower())
            if key not in seen:
                seen.add(key)
                unique.append(product)
        
        logger.info(f"\nDuplicates removed: {len(self.products) - len(unique)}")
        self.products = unique
    
    def save_to_csv(self, filename: str = 'real_scraped_products.csv'):
        """Save products to CSV"""
        if not self.products:
            logger.warning("No products to save!")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.products[0].keys())
                writer.writeheader()
                writer.writerows(self.products)
            
            logger.info(f"\n✓ Saved {len(self.products)} real products to: {filename}")
            return True
        except Exception as e:
            logger.error(f"Failed to save CSV: {e}")
            return False
    
    def run_all(self):
        """Run all scrapers"""
        logger.info("\n" + "="*70)
        logger.info(f"ENHANCED REAL PRODUCT SCRAPER - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("="*70 + "\n")
        
        self.scrape_multiple_shopify_stores()
        self.scrape_ajax_apis()
        self.scrape_static_sites()
        
        logger.info("\n" + "="*70)
        logger.info("DEDUPLICATION")
        logger.info("="*70)
        self.deduplicate()
        
        logger.info("\n" + "="*70)
        logger.info("SUMMARY")
        logger.info("="*70)
        logger.info(f"Total unique real products: {len(self.products)}")
        
        if self.products:
            brands = set(p['brand'] for p in self.products)
            retailers = set(p['retailer'] for p in self.products)
            print(f"Unique brands: {len(brands)}")
            print(f"Unique retailers: {len(retailers)}")
            print(f"\nBrands: {', '.join(sorted(brands)[:10])}...")
            print(f"Retailers: {', '.join(sorted(retailers))}")
            
            print("\nSample products:")
            for i, p in enumerate(self.products[:10], 1):
                print(f"{i}. {p['name'][:50]:50} | {p['brand']:15} | ${p['price']:.2f} | {p['retailer']}")
            
            self.save_to_csv()
            
            logger.info("\n✓ Ready to import to database:")
            logger.info("  python manage.py seed_products_1000 --csv real_scraped_products.csv")
        else:
            logger.error("✗ No products scraped!")
        
        return self.products

if __name__ == '__main__':
    scraper = EnhancedRealProductScraper()
    scraper.run_all()
