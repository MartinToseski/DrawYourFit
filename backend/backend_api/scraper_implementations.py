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
    """Example scraper for ZARA e-commerce"""
    
    def __init__(self):
        super().__init__(name="ZARA", base_url="https://www.zara.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        """
        Scrape a single product from ZARA
        Implementation depends on ZARA's HTML structure
        """
        html = self.fetch_url(product_url)
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract fields (these selectors are examples and would need to be adjusted)
            name = self._extract_text(soup, 'h1.product-title')
            brand = "ZARA"  # ZARA is the brand
            
            # Extract price
            price_text = self._extract_text(soup, 'span.price')
            price = self._parse_price(price_text)
            
            if not price:
                logger.warning(f"Could not parse price for {product_url}")
                return None
            
            # Extract image URL
            image_url = self._extract_url(soup, 'img.product-image', 'src')
            
            # Extract clothing type and gender from product page or URL
            clothing_type = self._detect_clothing_type(soup, product_url)
            gender = self._detect_gender(product_url)
            
            # Extract available sizes
            sizes = self._extract_sizes(soup)
            
            # Extract available colours
            colours = self._extract_colours(soup)
            
            # Extract material
            material = self._extract_text(soup, 'span.material')
            
            product = ScrapedProduct(
                name=name or "Unknown",
                brand=brand,
                retailer="ZARA",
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
            logger.error(f"Error scraping ZARA product {product_url}: {e}")
            return None
    
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        """Scrape multiple products from a ZARA category page"""
        html = self.fetch_url(category_url)
        if not html:
            return []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            product_links = soup.find_all('a', class_='product-link')
            
            products = []
            for link in product_links:
                product_url = link.get('href')
                if product_url and not product_url.startswith('http'):
                    product_url = self.base_url + product_url
                
                product = self.scrape_product(product_url)
                products.append(product)
            
            return products
        
        except Exception as e:
            logger.error(f"Error scraping ZARA category {category_url}: {e}")
            return []
    
    @staticmethod
    def _extract_text(soup, selector: str) -> Optional[str]:
        """Helper to extract text from HTML element"""
        element = soup.select_one(selector)
        return element.get_text(strip=True) if element else None
    
    @staticmethod
    def _extract_url(soup, selector: str, attribute: str) -> Optional[str]:
        """Helper to extract URL from HTML element"""
        element = soup.select_one(selector)
        if element:
            url = element.get(attribute)
            if url and not url.startswith('http'):
                return f"https://www.zara.com{url}"
            return url
        return None
    
    @staticmethod
    def _parse_price(price_text: str) -> Optional[ScrapedPrice]:
        """Parse price text and return ScrapedPrice object"""
        if not price_text:
            return None
        
        # Example: "€99.99" or "€99.99 €149.99"
        prices = re.findall(r'[\d.,]+', price_text)
        if not prices:
            return None
        
        try:
            amount = float(prices[0].replace(',', '.'))
            sale_amount = None
            if len(prices) > 1:
                sale_amount = float(prices[1].replace(',', '.'))
            
            return ScrapedPrice(
                amount=amount,
                currency="EUR",
                sale_amount=sale_amount
            )
        except (ValueError, IndexError):
            logger.warning(f"Could not parse price: {price_text}")
            return None
    
    @staticmethod
    def _extract_sizes(soup) -> List[str]:
        """Extract available sizes from product page"""
        sizes = []
        size_elements = soup.find_all('button', class_='size-option')
        
        for element in size_elements:
            size = element.get_text(strip=True)
            if size and size.upper() != "OUT OF STOCK":
                sizes.append(size)
        
        return sizes
    
    @staticmethod
    def _extract_colours(soup) -> List[ScrapedColour]:
        """Extract available colours from product page"""
        colours = []
        colour_elements = soup.find_all('div', class_='colour-swatch')
        
        for element in colour_elements:
            name = element.get('title', 'Unknown')
            hex_value = element.get('data-hex')
            
            colours.append(ScrapedColour(name=name, hex=hex_value))
        
        return colours
    
    @staticmethod
    def _detect_clothing_type(soup, product_url: str) -> GarmentType:
        """Detect clothing type from product page or URL"""
        url_lower = product_url.lower()
        
        if 'shirt' in url_lower or 'top' in url_lower:
            return GarmentType.SHIRT
        elif 'pant' in url_lower or 'jean' in url_lower:
            return GarmentType.PANTS
        elif 'dress' in url_lower:
            return GarmentType.DRESS
        elif 'jacket' in url_lower:
            return GarmentType.JACKET
        elif 'shoe' in url_lower:
            return GarmentType.SHOE
        
        return GarmentType.OTHER
    
    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        """Detect gender category from product URL"""
        url_lower = product_url.lower()
        
        if 'women' in url_lower or 'woman' in url_lower:
            return Gender.FEMALE
        elif 'men' in url_lower or 'man' in url_lower:
            return Gender.MALE
        
        return Gender.UNISEX


class H_MScraper(WebsiteScraper):
    """Example scraper for H&M"""
    
    def __init__(self):
        super().__init__(name="H&M", base_url="https://www2.hm.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        """Scrape a single product from H&M"""
        html = self.fetch_url(product_url)
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            name = self._extract_text(soup, 'h1.product-title')
            brand = "H&M"
            
            price_text = self._extract_text(soup, 'span.price')
            price = self._parse_price(price_text)
            
            if not price:
                return None
            
            image_url = self._extract_url(soup, 'img.main-image', 'src')
            
            clothing_type = self._detect_clothing_type(soup, product_url)
            gender = self._detect_gender(product_url)
            
            sizes = self._extract_sizes(soup)
            colours = self._extract_colours(soup)
            
            product = ScrapedProduct(
                name=name or "Unknown",
                brand=brand,
                retailer="H&M",
                product_url=product_url,
                image_url=image_url or "",
                clothing_type=clothing_type,
                gender=gender,
                price=price,
                available_sizes=sizes,
                available_colours=colours,
            )
            
            return product
        
        except Exception as e:
            logger.error(f"Error scraping H&M product {product_url}: {e}")
            return None
    
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        """Scrape multiple products from H&M category"""
        html = self.fetch_url(category_url)
        if not html:
            return []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            product_links = soup.find_all('a', class_='hm-product')
            
            products = []
            for link in product_links:
                product_url = link.get('href')
                if product_url:
                    product = self.scrape_product(product_url)
                    products.append(product)
            
            return products
        
        except Exception as e:
            logger.error(f"Error scraping H&M category {category_url}: {e}")
            return []
    
    @staticmethod
    def _extract_text(soup, selector: str) -> Optional[str]:
        element = soup.select_one(selector)
        return element.get_text(strip=True) if element else None
    
    @staticmethod
    def _extract_url(soup, selector: str, attribute: str) -> Optional[str]:
        element = soup.select_one(selector)
        return element.get(attribute) if element else None
    
    @staticmethod
    def _parse_price(price_text: str) -> Optional[ScrapedPrice]:
        if not price_text:
            return None
        
        prices = re.findall(r'[\d.,]+', price_text)
        if not prices:
            return None
        
        try:
            amount = float(prices[0].replace(',', '.'))
            return ScrapedPrice(amount=amount, currency="EUR")
        except (ValueError, IndexError):
            return None
    
    @staticmethod
    def _extract_sizes(soup) -> List[str]:
        sizes = []
        size_elements = soup.find_all('option', class_='size')
        for element in size_elements:
            size = element.get_text(strip=True)
            if size:
                sizes.append(size)
        return sizes
    
    @staticmethod
    def _extract_colours(soup) -> List[ScrapedColour]:
        colours = []
        colour_elements = soup.find_all('div', class_='colour')
        for element in colour_elements:
            name = element.get_text(strip=True)
            colours.append(ScrapedColour(name=name))
        return colours
    
    @staticmethod
    def _detect_clothing_type(soup, product_url: str) -> GarmentType:
        url_lower = product_url.lower()
        if 'shirt' in url_lower:
            return GarmentType.SHIRT
        elif 'pant' in url_lower:
            return GarmentType.PANTS
        elif 'dress' in url_lower:
            return GarmentType.DRESS
        return GarmentType.OTHER
    
    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        url_lower = product_url.lower()
        if 'women' in url_lower:
            return Gender.FEMALE
        elif 'men' in url_lower:
            return Gender.MALE
        return Gender.UNISEX


class LystScraper(WebsiteScraper):
    """
    Scraper for Lyst - "The Google of Fashion"
    Aggregates products from thousands of different retailers
    """
    
    def __init__(self):
        super().__init__(name="Lyst", base_url="https://www.lyst.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        """Scrape a single product from Lyst"""
        html = self.fetch_url(product_url)
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract product name and brand
            name = self._extract_text(soup, 'h1[data-testid="product-name"]')
            brand = self._extract_text(soup, 'a[data-testid="product-brand"]')
            
            # Extract price information
            price_text = self._extract_text(soup, 'span[data-testid="price"]')
            price = self._parse_price(price_text)
            
            if not price:
                logger.warning(f"Could not parse price for {product_url}")
                return None
            
            # Extract image URL
            image_url = self._extract_url(soup, 'img[data-testid="product-image"]', 'src')
            
            # Extract retailer name from Lyst
            retailer = self._extract_text(soup, 'a[data-testid="retailer-link"]') or "Unknown"
            
            # Extract clothing type and gender
            clothing_type = self._detect_clothing_type(soup, product_url)
            gender = self._detect_gender(product_url)
            
            # Extract available sizes
            sizes = self._extract_sizes(soup)
            
            # Extract available colours
            colours = self._extract_colours(soup)
            
            # Extract material from product description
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
            logger.error(f"Error scraping Lyst product {product_url}: {e}")
            return None
    
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        """Scrape multiple products from a Lyst category page"""
        html = self.fetch_url(category_url)
        if not html:
            return []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            product_elements = soup.find_all('a', attrs={'data-testid': 'product-link'})
            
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
            logger.error(f"Error scraping Lyst category {category_url}: {e}")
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
                return f"https://www.lyst.com{url}"
            return url
        return None
    
    @staticmethod
    def _parse_price(price_text: str) -> Optional[ScrapedPrice]:
        """Parse price text from Lyst (e.g., '€99.99' or '$99.99')"""
        if not price_text:
            return None
        
        # Extract all numbers from price text
        prices = re.findall(r'[\d.,]+', price_text)
        if not prices:
            return None
        
        try:
            # Determine currency from price text
            currency = "EUR"
            if "$" in price_text:
                currency = "USD"
            elif "£" in price_text:
                currency = "GBP"
            elif "¥" in price_text:
                currency = "JPY"
            
            amount = float(prices[0].replace(',', '.'))
            sale_amount = None
            
            # Check if there's a sale price (usually after the first price)
            if len(prices) > 1:
                potential_sale = float(prices[1].replace(',', '.'))
                if potential_sale < amount:
                    sale_amount = potential_sale
            
            return ScrapedPrice(
                amount=amount,
                currency=currency,
                sale_amount=sale_amount
            )
        except (ValueError, IndexError):
            logger.warning(f"Could not parse price: {price_text}")
            return None
    
    @staticmethod
    def _extract_sizes(soup) -> List[str]:
        """Extract available sizes from Lyst product page"""
        sizes = []
        
        # Look for size selector elements
        size_elements = soup.find_all('button', attrs={'data-testid': 'size-option'})
        
        if not size_elements:
            # Alternative selector
            size_elements = soup.find_all('span', class_='size')
        
        for element in size_elements:
            size = element.get_text(strip=True)
            if size and size.upper() != "OUT OF STOCK" and size.upper() != "SOLD OUT":
                sizes.append(size)
        
        return sizes
    
    @staticmethod
    def _extract_colours(soup) -> List[ScrapedColour]:
        """Extract available colours from Lyst product page"""
        colours = []
        
        # Look for colour selector elements
        colour_elements = soup.find_all('button', attrs={'data-testid': 'color-option'})
        
        if not colour_elements:
            # Alternative selector
            colour_elements = soup.find_all('div', class_='colour-option')
        
        for element in colour_elements:
            name = element.get('aria-label') or element.get_text(strip=True) or 'Unknown'
            
            # Try to extract hex color
            hex_value = element.get('data-hex')
            if not hex_value:
                style = element.get('style', '')
                hex_match = re.search(r'#[0-9A-Fa-f]{6}', style)
                hex_value = hex_match.group() if hex_match else None
            
            colours.append(ScrapedColour(name=name, hex=hex_value))
        
        return colours
    
    @staticmethod
    def _extract_material(soup) -> Optional[str]:
        """Extract material information from product description"""
        # Look for material in product details
        detail_elements = soup.find_all('p', class_='product-detail')
        
        for element in detail_elements:
            text = element.get_text(strip=True).lower()
            if 'material' in text or 'composition' in text:
                return element.get_text(strip=True)
        
        return None
    
    @staticmethod
    def _detect_clothing_type(soup, product_url: str) -> GarmentType:
        """Detect clothing type from Lyst category"""
        url_lower = product_url.lower()
        
        if 'shirt' in url_lower or 'top' in url_lower:
            return GarmentType.SHIRT
        elif 'pant' in url_lower or 'jean' in url_lower or 'trouser' in url_lower:
            return GarmentType.PANTS
        elif 'dress' in url_lower:
            return GarmentType.DRESS
        elif 'skirt' in url_lower:
            return GarmentType.SKIRT
        elif 'jacket' in url_lower or 'coat' in url_lower:
            return GarmentType.JACKET
        elif 'sweater' in url_lower or 'jumper' in url_lower or 'cardigan' in url_lower:
            return GarmentType.SWEATER
        elif 'shoe' in url_lower or 'boot' in url_lower or 'sneaker' in url_lower:
            return GarmentType.SHOE
        elif 'bag' in url_lower or 'hat' in url_lower or 'scarf' in url_lower:
            return GarmentType.ACCESSORY
        
        return GarmentType.OTHER
    
    @staticmethod
    def _detect_gender(product_url: str) -> Gender:
        """Detect gender category from Lyst URL"""
        url_lower = product_url.lower()
        
        if 'women' in url_lower or 'woman' in url_lower or 'womens' in url_lower:
            return Gender.FEMALE
        elif 'men' in url_lower or 'man' in url_lower or 'mens' in url_lower:
            return Gender.MALE
        elif 'unisex' in url_lower or 'gender-neutral' in url_lower:
            return Gender.UNISEX
        
        return Gender.UNISEX


class ShopStyleScraper(WebsiteScraper):
    """
    Scraper for ShopStyle - Similar to Lyst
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
            sale_amount = None
            
            if len(prices) > 1:
                potential_sale = float(prices[1].replace(',', '.'))
                if potential_sale < amount:
                    sale_amount = potential_sale
            
            return ScrapedPrice(
                amount=amount,
                currency=currency,
                sale_amount=sale_amount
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
ScraperFactory.register("Lyst", LystScraper)
ScraperFactory.register("ShopStyle", ShopStyleScraper)
