"""
Real product scraper using Playwright (headless browser)
Gets actual products from multiple fashion retailers
Install: pip install playwright && playwright install chromium
"""

import asyncio
from playwright.async_api import async_playwright
import json
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealProductScraper:
    """Scrapes real products using headless browser"""
    
    def __init__(self):
        self.products = []
    
    async def scrape_uniqlo(self):
        """Scrape from Uniqlo - relatively open to scraping"""
        logger.info("Starting Uniqlo scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Women's shirts
            url = "https://www.uniqlo.com/us/en/women-tops?quickView=true"
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait for products to load
            await page.wait_for_selector('[data-testid="productCardImage"]', timeout=10000)
            
            products = await page.query_selector_all('[data-testid="productItem"]')
            logger.info(f"Found {len(products)} Uniqlo products")
            
            for i, product in enumerate(products[:20]):  # Get first 20
                try:
                    name = await product.query_selector('[data-testid="productCardImage"]')
                    if name:
                        title = await name.get_attribute('alt')
                        price_elem = await product.query_selector('[data-testid="price"]')
                        price = await price_elem.text_content() if price_elem else "0"
                        price = float(price.replace('$', '').strip())
                        
                        self.products.append({
                            'name': title or 'Uniqlo Product',
                            'brand': 'Uniqlo',
                            'price': price,
                            'currency': 'USD',
                            'retailer': 'Uniqlo',
                            'garment_type': 'shirt',
                            'gender': 'female',
                            'material': 'Cotton',
                            'sizes': ['XS', 'S', 'M', 'L', 'XL'],
                            'product_url': url,
                            'image_url': '',
                        })
                except Exception as e:
                    logger.debug(f"Error parsing product: {e}")
            
            await browser.close()
        
        return self.products
    
    async def scrape_hm(self):
        """Scrape from H&M"""
        logger.info("Starting H&M scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            url = "https://www2.hm.com/en_us/men/products/tops.html"
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # H&M uses data attributes
            await page.wait_for_selector('[data-product-id]', timeout=10000)
            
            products = await page.query_selector_all('[data-product-id]')
            logger.info(f"Found {len(products)} H&M products")
            
            for i, product in enumerate(products[:20]):
                try:
                    name_elem = await product.query_selector('a[data-productid]')
                    if name_elem:
                        title = await name_elem.get_attribute('title')
                        price_elem = await product.query_selector('.price')
                        price_text = await price_elem.text_content() if price_elem else "0"
                        
                        try:
                            price = float(price_text.replace('$', '').split('-')[0].strip())
                        except:
                            price = 0
                        
                        self.products.append({
                            'name': title or 'H&M Product',
                            'brand': 'H&M',
                            'price': price,
                            'currency': 'USD',
                            'retailer': 'H&M',
                            'garment_type': 'shirt',
                            'gender': 'male',
                            'material': 'Cotton',
                            'sizes': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
                            'product_url': url,
                            'image_url': '',
                        })
                except Exception as e:
                    logger.debug(f"Error parsing product: {e}")
            
            await browser.close()
        
        return self.products
    
    async def scrape_forever21(self):
        """Scrape from Forever 21"""
        logger.info("Starting Forever 21 scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            url = "https://www.forever21.com/us/shop/womens-tops"
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait for product grid
            await page.wait_for_selector('.productCard', timeout=10000)
            
            products = await page.query_selector_all('.productCard')
            logger.info(f"Found {len(products)} Forever 21 products")
            
            for i, product in enumerate(products[:20]):
                try:
                    name_elem = await product.query_selector('.productName')
                    price_elem = await product.query_selector('.productPrice')
                    
                    name = await name_elem.text_content() if name_elem else 'Forever 21 Product'
                    price_text = await price_elem.text_content() if price_elem else '0'
                    
                    try:
                        price = float(price_text.replace('$', '').strip())
                    except:
                        price = 0
                    
                    self.products.append({
                        'name': name,
                        'brand': 'Forever 21',
                        'price': price,
                        'currency': 'USD',
                        'retailer': 'Forever 21',
                        'garment_type': 'shirt',
                        'gender': 'female',
                        'material': 'Cotton|Polyester',
                        'sizes': ['XS', 'S', 'M', 'L', 'XL'],
                        'product_url': url,
                        'image_url': '',
                    })
                except Exception as e:
                    logger.debug(f"Error parsing product: {e}")
            
            await browser.close()
        
        return self.products
    
    async def scrape_zappos(self):
        """Scrape from Zappos - shoes"""
        logger.info("Starting Zappos scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            url = "https://www.zappos.com/mens-shoes-running"
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait for products
            await page.wait_for_selector('[data-test-id="productCard"]', timeout=10000)
            
            products = await page.query_selector_all('[data-test-id="productCard"]')
            logger.info(f"Found {len(products)} Zappos products")
            
            for i, product in enumerate(products[:20]):
                try:
                    name_elem = await product.query_selector('[data-test-id="productName"]')
                    price_elem = await product.query_selector('[data-test-id="productPrice"]')
                    
                    name = await name_elem.text_content() if name_elem else 'Zappos Shoe'
                    price_text = await price_elem.text_content() if price_elem else '0'
                    
                    try:
                        price = float(price_text.replace('$', '').split('-')[0].strip())
                    except:
                        price = 0
                    
                    self.products.append({
                        'name': name,
                        'brand': name.split()[0],  # Extract brand from name
                        'price': price,
                        'currency': 'USD',
                        'retailer': 'Zappos',
                        'garment_type': 'shoe',
                        'gender': 'male',
                        'material': 'Synthetic|Leather',
                        'sizes': ['6', '7', '8', '9', '10', '11', '12', '13'],
                        'product_url': url,
                        'image_url': '',
                    })
                except Exception as e:
                    logger.debug(f"Error parsing product: {e}")
            
            await browser.close()
        
        return self.products
    
    async def run_all(self):
        """Run all scrapers"""
        logger.info("=" * 60)
        logger.info("REAL PRODUCT SCRAPER")
        logger.info("=" * 60)
        
        try:
            await self.scrape_uniqlo()
        except Exception as e:
            logger.warning(f"Uniqlo scrape failed: {e}")
        
        try:
            await self.scrape_hm()
        except Exception as e:
            logger.warning(f"H&M scrape failed: {e}")
        
        try:
            await self.scrape_forever21()
        except Exception as e:
            logger.warning(f"Forever 21 scrape failed: {e}")
        
        try:
            await self.scrape_zappos()
        except Exception as e:
            logger.warning(f"Zappos scrape failed: {e}")
        
        logger.info(f"\n✓ Total products scraped: {len(self.products)}")
        
        # Save to CSV
        if self.products:
            import csv
            with open('real_scraped_products.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.products[0].keys())
                writer.writeheader()
                writer.writerows(self.products)
            logger.info(f"✓ Saved to: real_scraped_products.csv")
            logger.info("\nNext step: python manage.py seed_products_1000 --csv real_scraped_products.csv")
        
        return self.products

if __name__ == '__main__':
    scraper = RealProductScraper()
    asyncio.run(scraper.run_all())
