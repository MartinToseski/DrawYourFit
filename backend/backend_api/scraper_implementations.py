"""
Example implementations of website-specific scrapers
Demonstrates AC2: How to create reusable scrapers for different websites
"""

import logging
from typing import List, Optional
from abc import ABC
from bs4 import BeautifulSoup
import re

from .scraper_service import (
    WebsiteScraper,
    ScrapedProduct,
    ScrapedPrice,
    ScrapedColour,
    GarmentType,
    Gender,
    ScraperFactory,
)

logger = logging.getLogger(__name__)


class ZaraaScraper(WebsiteScraper):
    """Best-effort scraper for ZARA product pages."""

    def __init__(self):
        super().__init__(name="ZARA", base_url="https://www.zara.com")

    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        html = self.fetch_url(product_url)
        if not html:
            return None

        try:
            soup = BeautifulSoup(html, 'html.parser')

            name = (
                self._extract_text(soup, 'meta[property="og:title"]', 'content')
                or self._extract_text(soup, 'h1')
                or "Unknown"
            )
            price_text = (
                self._extract_text(soup, 'meta[property="product:price:amount"]', 'content')
                or self._extract_text(soup, 'span[class*="price"]')
                or ""
            )
            price = self._parse_price(price_text)
            if not price:
                return None

            image_url = (
                self._extract_text(soup, 'meta[property="og:image"]', 'content')
                or product_url
            )
            sizes = self._extract_sizes(soup) or ["One Size"]
            colours = self._extract_colours(soup)

            return ScrapedProduct(
                name=name,
                brand="ZARA",
                retailer="ZARA",
                product_url=product_url,
                image_url=image_url,
                clothing_type=self._detect_clothing_type(product_url),
                gender=self._detect_gender(product_url),
                price=price,
                available_sizes=sizes,
                available_colours=colours,
                material=None,
            )
        except Exception as e:
            logger.error(f"Error scraping ZARA product {product_url}: {e}")
            return None

    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        html = self.fetch_url(category_url)
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        links = soup.find_all('a', href=True)
        products = []
        for link in links:
            href = link.get('href', '')
            if '-p' not in href:
                continue
            url = href if href.startswith('http') else f"{self.base_url}{href}"
            products.append(self.scrape_product(url))
        return products

    @staticmethod
    def _extract_text(soup, selector: str, attribute: Optional[str] = None) -> Optional[str]:
        element = soup.select_one(selector)
        if not element:
            return None
        if attribute:
            value = element.get(attribute)
            return value.strip() if isinstance(value, str) else None
        return element.get_text(strip=True)

    @staticmethod
    def _parse_price(price_text: str) -> Optional[ScrapedPrice]:
        if not price_text:
            return None
        prices = re.findall(r'[\d.,]+', price_text)
        if not prices:
            return None
        try:
            amount = float(prices[0].replace(',', '.'))
            currency = "USD"
            if "€" in price_text:
                currency = "EUR"
            elif "£" in price_text:
                currency = "GBP"
            return ScrapedPrice(amount=amount, currency=currency)
        except (ValueError, IndexError):
            return None

    @staticmethod
    def _extract_sizes(soup) -> List[str]:
        sizes = []
        for element in soup.find_all(['option', 'button']):
            text = element.get_text(strip=True)
            if text and len(text) <= 8 and text.upper() not in ["SELECT", "ADD", "BUY"]:
                sizes.append(text)
        return list(dict.fromkeys(sizes))[:12]

    @staticmethod
    def _extract_colours(soup) -> List[ScrapedColour]:
        colours = []
        for element in soup.find_all(['button', 'div'], attrs={'aria-label': True}):
            name = element.get('aria-label')
            if name:
                colours.append(ScrapedColour(name=name.strip()))
        return colours[:10]

    @staticmethod
    def _detect_clothing_type(product_url: str) -> GarmentType:
        url_lower = product_url.lower()
        if 'shirt' in url_lower or 'top' in url_lower or 'blouse' in url_lower:
            return GarmentType.SHIRT
        if 'jean' in url_lower or 'pant' in url_lower or 'trouser' in url_lower:
            return GarmentType.PANTS
        if 'dress' in url_lower:
            return GarmentType.DRESS
        if 'skirt' in url_lower:
            return GarmentType.SKIRT
        if 'jacket' in url_lower or 'coat' in url_lower or 'blazer' in url_lower:
            return GarmentType.JACKET
        if 'sweater' in url_lower or 'knit' in url_lower:
            return GarmentType.SWEATER
        if 'shoe' in url_lower or 'sneaker' in url_lower or 'sandal' in url_lower:
            return GarmentType.SHOE
        return GarmentType.OTHER

    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        url_lower = product_url.lower()
        if '/woman' in url_lower or '/women' in url_lower:
            return Gender.FEMALE
        if '/man' in url_lower or '/men' in url_lower:
            return Gender.MALE
        return Gender.UNISEX


class H_MScraper(WebsiteScraper):
    """Best-effort scraper for H&M product pages."""

    def __init__(self):
        super().__init__(name="H&M", base_url="https://www2.hm.com")

    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        html = self.fetch_url(product_url)
        if not html:
            return None

        try:
            soup = BeautifulSoup(html, 'html.parser')
            name = (
                self._extract_text(soup, 'meta[property="og:title"]', 'content')
                or self._extract_text(soup, 'h1')
                or "Unknown"
            )
            price_text = (
                self._extract_text(soup, 'meta[property="product:price:amount"]', 'content')
                or self._extract_text(soup, 'span[class*="price"]')
                or ""
            )
            price = ZaraaScraper._parse_price(price_text)
            if not price:
                return None

            image_url = (
                self._extract_text(soup, 'meta[property="og:image"]', 'content')
                or product_url
            )
            sizes = ["XS", "S", "M", "L", "XL"]
            colours = []

            return ScrapedProduct(
                name=name,
                brand="H&M",
                retailer="H&M",
                product_url=product_url,
                image_url=image_url,
                clothing_type=self._detect_clothing_type(product_url),
                gender=self._detect_gender(product_url),
                price=price,
                available_sizes=sizes,
                available_colours=colours,
                material=None,
            )
        except Exception as e:
            logger.error(f"Error scraping H&M product {product_url}: {e}")
            return None

    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        return []

    @staticmethod
    def _extract_text(soup, selector: str, attribute: Optional[str] = None) -> Optional[str]:
        element = soup.select_one(selector)
        if not element:
            return None
        if attribute:
            value = element.get(attribute)
            return value.strip() if isinstance(value, str) else None
        return element.get_text(strip=True)

    @staticmethod
    def _detect_clothing_type(product_url: str) -> GarmentType:
        return ZaraaScraper._detect_clothing_type(product_url)

    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        return ZaraaScraper._detect_gender(product_url)


class ShopStyleScraper(WebsiteScraper):
    """
    Scraper for ShopStyle
    Aggregates products from thousands of retailers
    """
    
    def __init__(self):
        super().__init__(name="ShopStyle", base_url="https://www.shopstyle.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        """Scrape a single product from ShopStyle"""
        html = self.fetch_url(product_url)
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract product name
            name = self._extract_text(soup, 'h1.product-name')
            if not name:
                name = self._extract_text(soup, 'h1[class*="title"]')
            
            # Extract brand
            brand = self._extract_text(soup, 'a.product-brand')
            if not brand:
                brand = self._extract_text(soup, 'span[class*="brand"]')
            
            # Extract price information
            price_text = self._extract_text(soup, 'span.product-price')
            if not price_text:
                price_text = self._extract_text(soup, 'span[class*="price"]')
            
            price = self._parse_price(price_text)
            
            if not price:
                logger.warning(f"Could not parse price for {product_url}")
                return None
            
            # Extract image URL
            image_url = self._extract_url(soup, 'img.product-image', 'src')
            if not image_url:
                image_url = self._extract_url(soup, 'img[class*="main-image"]', 'src')
            
            # Extract retailer name
            retailer = self._extract_text(soup, 'a.retailer-link')
            if not retailer:
                retailer = self._extract_text(soup, 'span[class*="retailer"]') or "Unknown"
            
            # Extract clothing type and gender
            clothing_type = self._detect_clothing_type(soup, product_url)
            gender = self._detect_gender(product_url)
            
            # Extract available sizes
            sizes = self._extract_sizes(soup)
            
            # Extract available colours
            colours = self._extract_colours(soup)
            
            # Extract material information
            material = self._extract_material(soup)
            
            product = ScrapedProduct(
                name=name or "Unknown",
                brand=brand or "Unknown Brand",
                retailer=retailer,
                product_url=product_url,
                image_url=image_url or "",
                clothing_type=clothing_type,
                gender=gender,
                price=price,
                available_sizes=sizes,
                available_colours=colours,
                material=material,
            )
            
            return product
        
        except Exception as e:
            logger.error(f"Error scraping ShopStyle product {product_url}: {e}")
            return None
    
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        """Scrape multiple products from a ShopStyle category"""
        html = self.fetch_url(category_url)
        if not html:
            return []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Look for product links in ShopStyle grid
            product_elements = soup.find_all('a', class_='productCard')
            if not product_elements:
                product_elements = soup.find_all('a', attrs={'class': lambda x: x and 'product' in x})
            
            products = []
            for element in product_elements:
                product_url = element.get('href')
                if product_url:
                    if not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    product = self.scrape_product(product_url)
                    products.append(product)
            
            return products
        
        except Exception as e:
            logger.error(f"Error scraping ShopStyle category {category_url}: {e}")
            return []
    
    @staticmethod
    def _extract_text(soup, selector: str) -> Optional[str]:
        element = soup.select_one(selector)
        return element.get_text(strip=True) if element else None
    
    @staticmethod
    def _extract_url(soup, selector: str, attribute: str) -> Optional[str]:
        element = soup.select_one(selector)
        if element:
            url = element.get(attribute)
            if url and not url.startswith('http'):
                return f"https://www.shopstyle.com{url}"
            return url
        return None
    
    @staticmethod
    def _parse_price(price_text: str) -> Optional[ScrapedPrice]:
        """Parse price text from ShopStyle"""
        if not price_text:
            return None
        
        prices = re.findall(r'[\d.,]+', price_text)
        if not prices:
            return None
        
        try:
            # Determine currency
            currency = "USD"
            if "€" in price_text:
                currency = "EUR"
            elif "£" in price_text:
                currency = "GBP"
            
            amount = float(prices[0].replace(',', '.'))
            
            return ScrapedPrice(
                amount=amount,
                currency=currency
            )
        except (ValueError, IndexError):
            logger.warning(f"Could not parse price: {price_text}")
            return None
    
    @staticmethod
    def _extract_sizes(soup) -> List[str]:
        """Extract available sizes from ShopStyle product"""
        sizes = []
        
        # Look for size selector
        size_elements = soup.find_all('button', class_='size-button')
        if not size_elements:
            size_elements = soup.find_all('option', class_='size-option')
        
        for element in size_elements:
            size = element.get_text(strip=True)
            if size and size.upper() not in ["OUT OF STOCK", "SOLD OUT"]:
                sizes.append(size)
        
        return sizes
    
    @staticmethod
    def _extract_colours(soup) -> List[ScrapedColour]:
        """Extract available colours from ShopStyle product"""
        colours = []
        
        # Look for colour options
        colour_elements = soup.find_all('button', class_='color-button')
        if not colour_elements:
            colour_elements = soup.find_all('div', class_='color-option')
        
        for element in colour_elements:
            name = element.get('title') or element.get_text(strip=True) or 'Unknown'
            
            # Extract hex color if available
            hex_value = element.get('data-color')
            if not hex_value:
                style = element.get('style', '')
                hex_match = re.search(r'#[0-9A-Fa-f]{6}', style)
                hex_value = hex_match.group() if hex_match else None
            
            colours.append(ScrapedColour(name=name, hex=hex_value))
        
        return colours
    
    @staticmethod
    def _extract_material(soup) -> Optional[str]:
        """Extract material from product details"""
        # Look for product details section
        details = soup.find_all('li', class_='product-detail')
        
        for detail in details:
            text = detail.get_text(strip=True).lower()
            if 'material' in text or 'composition' in text or 'fabric' in text:
                return detail.get_text(strip=True)
        
        return None
    
    @staticmethod
    def _detect_clothing_type(soup, product_url: str) -> GarmentType:
        """Detect clothing type from ShopStyle"""
        url_lower = product_url.lower()
        
        if 'shirt' in url_lower or 'top' in url_lower or 'blouse' in url_lower:
            return GarmentType.SHIRT
        elif 'pant' in url_lower or 'jean' in url_lower or 'trouser' in url_lower:
            return GarmentType.PANTS
        elif 'dress' in url_lower:
            return GarmentType.DRESS
        elif 'skirt' in url_lower:
            return GarmentType.SKIRT
        elif 'jacket' in url_lower or 'coat' in url_lower or 'blazer' in url_lower:
            return GarmentType.JACKET
        elif 'sweater' in url_lower or 'jumper' in url_lower or 'cardigan' in url_lower:
            return GarmentType.SWEATER
        elif 'shoe' in url_lower or 'boot' in url_lower or 'sneaker' in url_lower:
            return GarmentType.SHOE
        elif 'bag' in url_lower or 'hat' in url_lower or 'scarf' in url_lower or 'jewelry' in url_lower:
            return GarmentType.ACCESSORY
        
        return GarmentType.OTHER
    
    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        """Detect gender from ShopStyle URL"""
        url_lower = product_url.lower()
        
        if 'women' in url_lower or 'womens' in url_lower:
            return Gender.FEMALE
        elif 'men' in url_lower or 'mens' in url_lower:
            return Gender.MALE
        elif 'unisex' in url_lower or 'neutral' in url_lower:
            return Gender.UNISEX
        
        return Gender.UNISEX


# Register scrapers
ScraperFactory.register("ZARA", ZaraaScraper)
ScraperFactory.register("H&M", H_MScraper)
ScraperFactory.register("ShopStyle", ShopStyleScraper)
