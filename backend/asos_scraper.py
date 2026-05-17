"""
ASOS clothing scraper
Extracts real product data from ASOS with sizes, prices, and images
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import logging

logger = logging.getLogger(__name__)

class AOSSScraper:
    """Scraper for ASOS - The online fashion retailer"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.base_url = "https://www.asos.com"
        
        # ASOS category URLs
        self.categories = {
            'mens_tops': 'https://www.asos.com/men/t-shirts-vests/cat/?cid=3602&page=',
            'mens_pants': 'https://www.asos.com/men/trousers/cat/?cid=3592&page=',
            'mens_jackets': 'https://www.asos.com/men/jackets-coats/cat/?cid=3623&page=',
            'womens_tops': 'https://www.asos.com/women/tops/cat/?cid=4172&page=',
            'womens_dresses': 'https://www.asos.com/women/dresses/cat/?cid=4173&page=',
            'womens_pants': 'https://www.asos.com/women/trousers/cat/?cid=4174&page=',
        }
    
    def fetch_category_products(self, category_url, pages=5):
        """Extract product URLs from category pagination"""
        product_urls = []
        
        for page in range(1, pages + 1):
            try:
                url = f"{category_url}{page}"
                resp = requests.get(url, headers=self.headers, timeout=10)
                
                if resp.status_code != 200:
                    logger.warning(f"Failed to fetch page {page}: {resp.status_code}")
                    break
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                
                # Find product links
                product_links = soup.find_all('a', {'data-testid': 'productCardImg'})
                
                if not product_links:
                    # Try alternative selector
                    product_links = soup.find_all('a', class_=re.compile(r'productImageWrapper', re.I))
                
                page_products = 0
                for link in product_links:
                    href = link.get('href')
                    if href and 'asos.com' in href:
                        if not href.startswith('http'):
                            href = self.base_url + href
                        product_urls.append(href)
                        page_products += 1
                
                logger.info(f"Found {page_products} products on page {page}")
                
                if page_products == 0:
                    break
                    
            except Exception as e:
                logger.error(f"Error fetching page {page}: {e}")
                break
        
        return product_urls
    
    def parse_product(self, product_url):
        """Parse individual product page for all data"""
        try:
            resp = requests.get(product_url, headers=self.headers, timeout=10)
            if resp.status_code != 200:
                logger.warning(f"Failed to fetch product: {resp.status_code}")
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # Extract JSON-LD data
            json_ld = soup.find('script', {'type': 'application/ld+json'})
            if not json_ld:
                return None
            
            try:
                data = json.loads(json_ld.string)
            except:
                return None
            
            # Extract basic info
            name = data.get('name', 'Unknown')
            brand = data.get('brand', {}).get('name', 'ASOS')
            if isinstance(brand, dict):
                brand = brand.get('name', 'ASOS')
            
            # Extract price
            price_data = data.get('offers', {})
            if isinstance(price_data, list) and len(price_data) > 0:
                price_data = price_data[0]
            
            price = float(price_data.get('price', 0)) if price_data.get('price') else 0
            currency = price_data.get('priceCurrency', 'USD')
            
            # Extract image
            images = data.get('image', [])
            if isinstance(images, str):
                images = [images]
            image_url = images[0] if images else ''
            
            # Extract sizes from page HTML
            sizes = self.extract_sizes(soup)
            
            # Infer gender and garment type
            gender = self.infer_gender(product_url)
            garment_type = self.infer_garment_type(name, product_url)
            
            return {
                'name': name,
                'brand': brand,
                'price': price,
                'currency': currency,
                'image_url': image_url,
                'sizes': sizes,
                'gender': gender,
                'garment_type': garment_type,
                'product_url': product_url,
                'retailer': 'ASOS'
            }
        
        except Exception as e:
            logger.error(f"Error parsing product {product_url}: {e}")
            return None
    
    def extract_sizes(self, soup):
        """Extract available sizes from product page"""
        sizes = []
        
        # Look for size selector buttons
        size_buttons = soup.find_all('button', {'data-testid': re.compile(r'sizeSelect', re.I)})
        
        for button in size_buttons:
            size_text = button.get_text(strip=True)
            if size_text and size_text not in ['Out of stock']:
                sizes.append(size_text)
        
        # If no sizes found, try alternative method
        if not sizes:
            size_divs = soup.find_all(class_=re.compile(r'size', re.I))
            for div in size_divs:
                text = div.get_text(strip=True)
                if text and len(text) < 10:
                    sizes.append(text)
        
        # Remove duplicates and limit
        sizes = list(set(sizes))[:8]
        
        return sizes if sizes else ['One Size']
    
    def infer_gender(self, product_url):
        """Infer gender from URL or product context"""
        url_lower = product_url.lower()
        if 'women' in url_lower:
            return 'female'
        if 'men' in url_lower:
            return 'male'
        return 'unisex'
    
    def infer_garment_type(self, name, product_url):
        """Infer garment type from name and URL"""
        combined = f"{name} {product_url}".lower()
        
        if any(x in combined for x in ['dress', 'gown', 'maxi']):
            return 'dress'
        if any(x in combined for x in ['shirt', 't-shirt', 'blouse', 'tee', 'top']):
            return 'shirt'
        if any(x in combined for x in ['jacket', 'coat', 'blazer', 'parka']):
            return 'jacket'
        if any(x in combined for x in ['pant', 'trouser', 'jean', 'legging', 'slack']):
            return 'pants'
        if any(x in combined for x in ['sweater', 'hoodie', 'cardigan', 'jumper']):
            return 'sweater'
        if any(x in combined for x in ['shoe', 'boot', 'sneaker', 'loafer']):
            return 'shoe'
        if any(x in combined for x in ['bag', 'backpack', 'belt', 'scarf', 'hat']):
            return 'accessory'
        
        return 'other'


if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.INFO)
    
    scraper = AOSSScraper()
    
    # Test category scraping
    print("Fetching ASOS products...")
    urls = scraper.fetch_category_products(scraper.categories['mens_tops'], pages=1)
    print(f"Found {len(urls)} product URLs")
    
    # Test product parsing
    if urls:
        product = scraper.parse_product(urls[0])
        if product:
            print(f"\nSample product:")
            for key, value in product.items():
                print(f"  {key}: {value}")
