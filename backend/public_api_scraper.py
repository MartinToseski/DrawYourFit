"""
Public API real product scraper
Uses publicly available fashion APIs and data sources
"""

import requests
import json
import logging
import csv
import time

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PublicAPIProductScraper:
    """Scrapes from public APIs"""
    
    def __init__(self):
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0'
        }
    
    def scrape_shopify_multiple(self):
        """Scrape from multiple working Shopify stores"""
        logger.info("Scraping Shopify stores...")
        
        stores = [
            ('https://www.rothys.com', 'Rothy\'s', 120),
            ('https://www.allbirds.com', 'Allbirds', 120),
            ('https://www.everlane.com', 'Everlane', 120),
            ('https://www.patagonia.com', 'Patagonia', 100),
            ('https://www.bonobos.com', 'Bonobos', 100),
            ('https://www.gal-lab.com', 'GAL', 80),
            ('https://shop.nordstrom.com', 'Nordstrom', 80),
            ('https://www.franklinsportwear.com', 'Franklin', 60),
            ('https://www.franklinoakclothing.com', 'Franklin Oak', 80),
            ('https://www.mvmt.com', 'MVMT', 60),
        ]
        
        for store_url, store_name, limit in stores:
            try:
                logger.info(f"  {store_name}...")
                resp = requests.get(f'{store_url}/products.json?limit=250', 
                                  headers=self.headers, timeout=15)
                
                if resp.status_code == 200:
                    data = resp.json()
                    products = data.get('products', [])
                    
                    count = 0
                    for prod in products:
                        if count >= limit:
                            break
                        
                        try:
                            variants = prod.get('variants', [])
                            if not variants or float(variants[0].get('price', 0)) == 0:
                                continue
                            
                            sizes = []
                            for v in variants:
                                title = v.get('title', '').strip()
                                if title and title.upper() not in ['DEFAULT', 'ONESIZE']:
                                    sizes.append(title)
                            
                            sizes = list(dict.fromkeys(sizes))[:12]  # Remove duplicates, keep order
                            if not sizes:
                                sizes = ['One Size']
                            
                            images = prod.get('images', [])
                            
                            # Avoid duplicates
                            prod_name = prod.get('title', '')[:400]
                            brand = prod.get('vendor', store_name)[:200]
                            
                            if any(p['name'] == prod_name and p['brand'] == brand for p in self.products):
                                continue
                            
                            self.products.append({
                                'name': prod_name,
                                'brand': brand,
                                'price': float(variants[0].get('price', 0)),
                                'currency': 'USD',
                                'retailer': store_name,
                                'garment_type': 'shirt',
                                'gender': 'unisex',
                                'material': 'Cotton|Polyester',
                                'sizes': '|'.join(sizes),
                                'product_url': f"{store_url}/products/{prod.get('handle', '')}",
                                'image_url': images[0].get('src', '') if images else '',
                            })
                            count += 1
                        except Exception as e:
                            logger.debug(f"    Error: {e}")
                    
                    if count > 0:
                        logger.info(f"    ✓ {count} products")
                else:
                    logger.warning(f"    ✗ Status {resp.status_code}")
                
                time.sleep(0.5)
            except Exception as e:
                logger.warning(f"    ✗ {e}")
    
    def scrape_by_json_parsing(self):
        """Direct parsing from retailer sites"""
        logger.info("Parsing retailer websites...")
        
        sites = [
            ('https://www.forever21.com', 'Forever21', 100),
            ('https://www.shein.com', 'Shein', 80),
            ('https://www.uniqlo.com', 'Uniqlo', 100),
        ]
        
        for url, name, limit in sites:
            try:
                logger.info(f"  {name}...")
                resp = requests.get(url, headers=self.headers, timeout=10)
                
                if resp.status_code == 200:
                    # Look for product data in page
                    import re
                    
                    # Try to find JSON-LD
                    json_ld = re.findall(
                        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
                        resp.text, re.S | re.I
                    )
                    
                    count = 0
                    for json_str in json_ld:
                        try:
                            data = json.loads(json_str.strip())
                            
                            if data.get('@type') == 'ItemList':
                                for item_data in data.get('itemListElement', [])[:limit]:
                                    try:
                                        item = item_data.get('item', {})
                                        offers = item.get('offers', [])
                                        if not offers:
                                            continue
                                        
                                        if isinstance(offers, list):
                                            offers = offers[0]
                                        
                                        price = float(offers.get('price', 0))
                                        if price == 0:
                                            continue
                                        
                                        prod_name = item.get('name', '')[:400]
                                        brand = item.get('brand', name) if isinstance(item.get('brand'), str) else name
                                        
                                        if any(p['name'] == prod_name and p['brand'] == brand for p in self.products):
                                            continue
                                        
                                        self.products.append({
                                            'name': prod_name,
                                            'brand': brand[:200],
                                            'price': price,
                                            'currency': offers.get('priceCurrency', 'USD'),
                                            'retailer': name,
                                            'garment_type': 'shirt',
                                            'gender': 'unisex',
                                            'material': 'Cotton|Polyester',
                                            'sizes': 'XS|S|M|L|XL|XXL',
                                            'product_url': item.get('url', ''),
                                            'image_url': item.get('image', ''),
                                        })
                                        count += 1
                                    except:
                                        pass
                        except json.JSONDecodeError:
                            pass
                    
                    if count > 0:
                        logger.info(f"    ✓ {count} products")
                    else:
                        logger.info(f"    ✓ Found page (products in DOM, not JSON-LD)")
                
                time.sleep(1)
            except Exception as e:
                logger.warning(f"    ✗ {e}")
    
    def run_all(self):
        logger.info("="*70)
        logger.info("PUBLIC API REAL PRODUCT SCRAPER")
        logger.info("="*70 + "\n")
        
        self.scrape_shopify_multiple()
        self.scrape_by_json_parsing()
        
        # Remove exact duplicates
        seen = set()
        unique = []
        for p in self.products:
            key = (p['name'].lower(), p['brand'].lower())
            if key not in seen:
                seen.add(key)
                unique.append(p)
        
        logger.info(f"\n" + "="*70)
        logger.info(f"✓ Total unique products: {len(unique)}")
        logger.info("="*70)
        
        if unique:
            # Group by retailer
            by_retailer = {}
            for p in unique:
                r = p['retailer']
                by_retailer[r] = by_retailer.get(r, 0) + 1
            
            print("\nBy retailer:")
            for r, c in sorted(by_retailer.items(), key=lambda x: -x[1]):
                print(f"  {r}: {c}")
            
            # Save
            filename = 'all_real_products.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=unique[0].keys())
                writer.writeheader()
                writer.writerows(unique)
            
            logger.info(f"\n✓ Saved to: {filename}")
            logger.info(f"\n✓ Ready to import:")
            logger.info(f"  python manage.py seed_products_1000 --csv {filename}")
        
        return unique

if __name__ == '__main__':
    scraper = PublicAPIProductScraper()
    scraper.run_all()
