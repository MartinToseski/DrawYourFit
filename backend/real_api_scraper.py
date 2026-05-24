"""
Real product scraper using retailer APIs
Gets actual products from public API endpoints
"""

import requests
import json
import logging
from typing import List, Dict
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealProductAPIScraper:
    """Scrapes real products from retailer APIs"""
    
    def __init__(self):
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_shopify_stores(self):
        """Scrape from open Shopify stores"""
        logger.info("Scraping Shopify-based stores...")
        
        # Many fashion brands use Shopify and expose product JSON
        shopify_urls = [
            # These are Shopify stores with public JSON APIs
            'https://www.gymshark.com/products.json?limit=100',
            'https://www.rothys.com/products.json?limit=100', 
        ]
        
        for url in shopify_urls:
            try:
                logger.info(f"Fetching: {url}")
                resp = requests.get(url, headers=self.headers, timeout=10)
                
                if resp.status_code == 200:
                    data = resp.json()
                    products = data.get('products', [])
                    logger.info(f"Found {len(products)} products")
                    
                    for product in products[:50]:
                        try:
                            variants = product.get('variants', [])
                            sizes = [v.get('title', '') for v in variants][:8]
                            
                            price = float(product.get('variants', [{}])[0].get('price', 0)) if variants else 0
                            
                            images = product.get('images', [])
                            image_url = images[0].get('src', '') if images else ''
                            
                            self.products.append({
                                'name': product.get('title', 'Unknown')[:400],
                                'brand': product.get('vendor', 'Unknown')[:200],
                                'price': price,
                                'currency': 'USD',
                                'retailer': url.split('/')[2],
                                'garment_type': 'shirt',
                                'gender': 'unisex',
                                'material': 'Cotton',
                                'sizes': '|'.join(sizes) if sizes else 'One Size',
                                'product_url': product.get('handle', ''),
                                'image_url': image_url,
                            })
                        except Exception as e:
                            logger.debug(f"Error parsing product: {e}")
                
                time.sleep(2)  # Rate limit
                
            except Exception as e:
                logger.warning(f"Failed to scrape {url}: {e}")
    
    def scrape_forever21_api(self):
        """Scrape Forever 21 via API"""
        logger.info("Scraping Forever 21 API...")
        
        try:
            # Forever 21 has a category API
            url = "https://www.forever21.com/us/shop/api/store/productSearch"
            params = {
                'query': 'tops',
                'start': '0',
                'pagesize': '100',
                'sort': 'popularity',
            }
            
            resp = requests.get(url, params=params, headers=self.headers, timeout=10)
            
            if resp.status_code == 200:
                data = resp.json()
                products = data.get('Products', [])
                logger.info(f"Found {len(products)} Forever 21 products")
                
                for product in products[:50]:
                    try:
                        self.products.append({
                            'name': product.get('ProductName', 'Unknown')[:400],
                            'brand': 'Forever 21',
                            'price': float(product.get('Price', 0)),
                            'currency': 'USD',
                            'retailer': 'Forever 21',
                            'garment_type': 'shirt',
                            'gender': 'female',
                            'material': 'Cotton|Polyester',
                            'sizes': 'XS|S|M|L|XL',
                            'product_url': f"https://www.forever21.com{product.get('ProductUrl', '')}",
                            'image_url': product.get('ProductImageUrl', ''),
                        })
                    except Exception as e:
                        logger.debug(f"Error parsing product: {e}")
            
            time.sleep(2)
            
        except Exception as e:
            logger.warning(f"Forever 21 API scrape failed: {e}")
    
    def scrape_public_fashion_api(self):
        """Try public fashion API if available"""
        logger.info("Checking public fashion APIs...")
        
        try:
            # Some public APIs for fashion
            url = "https://api.example-fashion.com/products"
            # This is a placeholder - would need real API
            resp = requests.get(url, headers=self.headers, timeout=5)
        except:
            pass
    
    def scrape_json_ld_from_sites(self):
        """Extract JSON-LD structured data from retailer sites"""
        logger.info("Extracting JSON-LD from retailer sites...")
        
        sites = [
            {
                'url': 'https://www.uniqlo.com/us/en/men-tops',
                'retailer': 'Uniqlo',
                'gender': 'male',
                'garment': 'shirt'
            },
            {
                'url': 'https://www.hm.com/us/en/men/products/tops/t-shirts',
                'retailer': 'H&M',
                'gender': 'male',
                'garment': 'shirt'
            }
        ]
        
        for site in sites:
            try:
                logger.info(f"Fetching: {site['url']}")
                resp = requests.get(site['url'], headers=self.headers, timeout=10)
                
                if resp.status_code == 200:
                    # Look for JSON-LD structured data
                    import re
                    json_ld_matches = re.findall(
                        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
                        resp.text,
                        re.S | re.I
                    )
                    
                    logger.info(f"Found {len(json_ld_matches)} JSON-LD blocks")
                    
                    for json_str in json_ld_matches[:10]:
                        try:
                            data = json.loads(json_str.strip())
                            
                            if isinstance(data, dict) and data.get('@type') == 'ItemList':
                                items = data.get('itemListElement', [])
                                logger.info(f"Found {len(items)} items in ItemList")
                                
                                for item_data in items[:50]:
                                    try:
                                        item = item_data.get('item', {})
                                        if not item:
                                            continue
                                        
                                        # Extract price
                                        offers = item.get('offers', {})
                                        if isinstance(offers, list) and offers:
                                            offers = offers[0]
                                        
                                        price = float(offers.get('price', 0)) if offers else 0
                                        
                                        self.products.append({
                                            'name': item.get('name', 'Unknown')[:400],
                                            'brand': item.get('brand', {}).get('name', site['retailer'])[:200] if isinstance(item.get('brand'), dict) else item.get('brand', site['retailer']),
                                            'price': price,
                                            'currency': offers.get('priceCurrency', 'USD') if offers else 'USD',
                                            'retailer': site['retailer'],
                                            'garment_type': site['garment'],
                                            'gender': site['gender'],
                                            'material': 'Cotton',
                                            'sizes': 'XS|S|M|L|XL|XXL',
                                            'product_url': item.get('url', ''),
                                            'image_url': item.get('image', ''),
                                        })
                                    except Exception as e:
                                        logger.debug(f"Error parsing item: {e}")
                        except json.JSONDecodeError:
                            continue
                
                time.sleep(2)
                
            except Exception as e:
                logger.warning(f"Failed to scrape {site['url']}: {e}")
    
    def run_all(self):
        """Run all scrapers"""
        logger.info("=" * 70)
        logger.info("REAL PRODUCT API SCRAPER")
        logger.info("=" * 70)
        logger.info("")
        
        self.scrape_shopify_stores()
        self.scrape_forever21_api()
        self.scrape_json_ld_from_sites()
        
        # Deduplicate products by name and brand
        seen = set()
        unique_products = []
        
        for product in self.products:
            key = (product['name'], product['brand'])
            if key not in seen:
                seen.add(key)
                unique_products.append(product)
        
        logger.info(f"\n{'='*70}")
        logger.info(f"✓ Total products scraped: {len(unique_products)}")
        logger.info(f"{'='*70}")
        
        # Save to CSV
        if unique_products:
            import csv
            filename = 'real_scraped_products.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=unique_products[0].keys())
                writer.writeheader()
                writer.writerows(unique_products)
            
            logger.info(f"\n✓ Saved {len(unique_products)} products to: {filename}")
            logger.info(f"\nNext steps:")
            logger.info(f"1. Review the CSV file: real_scraped_products.csv")
            logger.info(f"2. Import to database:")
            logger.info(f"   python manage.py seed_products_1000 --csv real_scraped_products.csv")
            logger.info(f"3. View API:")
            logger.info(f"   python manage.py runserver")
            logger.info(f"   http://127.0.0.1:8000/api/products/")
            
            # Show sample
            logger.info(f"\nSample products:")
            for i, p in enumerate(unique_products[:5], 1):
                logger.info(f"{i}. {p['name'][:50]:50} | {p['brand']:15} | ${p['price']:.2f}")
        else:
            logger.warning("No products scraped! APIs may be blocked or changed.")
        
        return unique_products

if __name__ == '__main__':
    scraper = RealProductAPIScraper()
    scraper.run_all()
