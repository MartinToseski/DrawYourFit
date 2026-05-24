"""
Clothing website scrapeability test
Tests multiple retailers to find the best one for reliable data extraction
"""

import requests
from bs4 import BeautifulSoup
import json
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

websites = {
    "H&M": {
        "url": "https://www2.hm.com/en_us/men/products/tops.html",
        "test_urls": [
            "https://www2.hm.com/en_us/productpage.0850009001.html",
        ]
    },
    "Uniqlo": {
        "url": "https://www.uniqlo.com/us/en/men-tops",
        "test_urls": [
            "https://www.uniqlo.com/us/en/products/E426248-000?colorDisplayedIndex=0&sizeTypeName=null",
        ]
    },
    "Forever21": {
        "url": "https://www.forever21.com/us/shop/mens-tops",
        "test_urls": [
            "https://www.forever21.com/us/shop/mens-tops",
        ]
    },
    "ASOS": {
        "url": "https://www.asos.com/men/t-shirts-vests/cat/?cid=3602",
        "test_urls": [
            "https://www.asos.com/men/t-shirts-vests/cat/?cid=3602",
        ]
    },
    "Shein": {
        "url": "https://us.shein.com/men-shirts-c-2095.html",
        "test_urls": [
            "https://us.shein.com/men-shirts-c-2095.html",
        ]
    }
}

def test_website(name, url):
    """Test if website is easily scrapeable"""
    try:
        print(f"\n{'='*60}")
        print(f"Testing: {name}")
        print(f"URL: {url}")
        print('='*60)
        
        resp = requests.get(url, headers=headers, timeout=10)
        print(f"Status: {resp.status_code}")
        
        if resp.status_code != 200:
            print(f"❌ Failed to access (status {resp.status_code})")
            return False
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Check for JSON-LD structured data
        json_ld = soup.find_all('script', {'type': 'application/ld+json'})
        if json_ld:
            print(f"✓ Has JSON-LD structured data ({len(json_ld)} blocks)")
        
        # Check for product data in common patterns
        has_product_data = False
        
        # Look for product containers
        product_containers = soup.find_all(class_=re.compile(r'product|item', re.I))
        if product_containers:
            print(f"✓ Found {min(len(product_containers), 20)} product containers")
            has_product_data = True
        
        # Look for price data
        prices = soup.find_all(string=re.compile(r'\$\d+'))
        if prices:
            print(f"✓ Found pricing data ({len(prices[:5])} price tags)")
        
        # Look for product names/titles
        titles = soup.find_all(['h1', 'h2', 'h3'], class_=re.compile(r'product|title', re.I))
        if titles:
            print(f"✓ Found {min(len(titles), 10)} product titles")
            has_product_data = True
        
        # Check for data attributes
        data_attrs = soup.find_all(attrs={'data-product-id': True})
        if data_attrs:
            print(f"✓ Found {len(data_attrs)} items with data-product-id")
            has_product_data = True
        
        # Check robots.txt
        try:
            robots_url = url.split('/')[2]
            robots_resp = requests.get(f"https://{robots_url}/robots.txt", timeout=5)
            if robots_resp.status_code == 200:
                if 'Disallow: /' not in robots_resp.text:
                    print("✓ robots.txt allows some scraping")
                else:
                    print("⚠ robots.txt may block scraping")
        except:
            pass
        
        if has_product_data:
            print(f"\n✅ {name} appears SCRAPEABLE")
            return True
        else:
            print(f"\n⚠ {name} may be harder to scrape")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Timeout (too slow or blocked)")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("CLOTHING WEBSITE SCRAPEABILITY TEST")
    print("="*60)
    
    results = {}
    for name, config in websites.items():
        results[name] = test_website(name, config["url"])
    
    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    
    scrapeable = [name for name, success in results.items() if success]
    
    if scrapeable:
        print(f"\n✅ RECOMMENDED FOR SCRAPING: {', '.join(scrapeable)}")
        print("\nTo scrape from these sites, you'll need to:")
        print("1. Extract product URLs from category pages")
        print("2. Parse individual product pages for: name, brand, price, sizes, images")
        print("3. Handle pagination carefully with delays between requests")
    else:
        print("\n⚠ None of these sites appear easily scrapeable")
        print("Consider using:")
        print("- Public APIs (if available)")
        print("- Open data sources")
        print("- Affiliate feeds")
        print("- Data providers like Shopify")

if __name__ == '__main__':
    main()
