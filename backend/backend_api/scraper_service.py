"""
Web Scraper Service for Fashion E-commerce Sites
Implements AC1, AC2, AC3 for KAN-27:
- AC1: Define fields to be scraped (image_url, clothing_type, price, size, name, colours, gender)
- AC2: Reusable scraping function for different websites
- AC3: Validation and error handling logic
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry as URLRetry
from datetime import datetime

logger = logging.getLogger(__name__)


# AC1: Define the fields to be scraped
class GarmentType(str, Enum):
    """Enumeration of clothing types"""
    SHIRT = "shirt"
    PANTS = "pants"
    DRESS = "dress"
    SKIRT = "skirt"
    JACKET = "jacket"
    SWEATER = "sweater"
    SHOE = "shoe"
    ACCESSORY = "accessory"
    OTHER = "other"


class Gender(str, Enum):
    """Enumeration of gender categories"""
    MALE = "male"
    FEMALE = "female"
    UNISEX = "unisex"


@dataclass
class ScrapedColour:
    """Represents a colour variant of a product"""
    name: str
    hex: Optional[str] = None

    def validate(self) -> bool:
        """Validate colour data"""
        if not self.name or not isinstance(self.name, str):
            logger.warning(f"Invalid colour name: {self.name}")
            return False
        if self.hex and not isinstance(self.hex, str):
            logger.warning(f"Invalid hex value: {self.hex}")
            return False
        return True


@dataclass
class ScrapedPrice:
    """Represents price information"""
    amount: float
    currency: str = "EUR"
    sale_amount: Optional[float] = None

    def validate(self) -> bool:
        """Validate price data"""
        if not isinstance(self.amount, (int, float)) or self.amount < 0:
            logger.warning(f"Invalid price amount: {self.amount}")
            return False
        if self.sale_amount is not None and (
            not isinstance(self.sale_amount, (int, float)) or self.sale_amount < 0
        ):
            logger.warning(f"Invalid sale amount: {self.sale_amount}")
            return False
        if self.sale_amount and self.sale_amount >= self.amount:
            logger.warning("Sale price should be less than regular price")
            return False
        return True


@dataclass
class ScrapedProduct:
    """AC1: Define all fields to be scraped from a product"""
    
    # Basic product information
    name: str
    brand: str
    retailer: str
    product_url: str
    image_url: str
    
    # Clothing specific fields
    clothing_type: GarmentType  # AC1: clothing type
    gender: Gender  # AC1: gender
    
    # Pricing
    price: ScrapedPrice  # AC1: price
    
    # Variants
    available_sizes: List[str] = field(default_factory=list)  # AC1: sizes available
    available_colours: List[ScrapedColour] = field(default_factory=list)  # AC1: colours available
    
    # Additional fields
    material: Optional[str] = None
    garment_subtype: Optional[str] = None
    scrape_timestamp: datetime = field(default_factory=datetime.now)
    
    def validate_all(self) -> tuple[bool, List[str]]:
        """
        AC3: Comprehensive validation of scraped product
        Returns: (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields validation
        if not self.name or not isinstance(self.name, str):
            errors.append("Product name is missing or invalid")
        
        if not self.brand or not isinstance(self.brand, str):
            errors.append("Brand is missing or invalid")
        
        if not self.product_url or not isinstance(self.product_url, str):
            errors.append("Product URL is missing or invalid")
        
        if not self.image_url or not isinstance(self.image_url, str):
            errors.append("Image URL is missing or invalid")
        
        # Validate URL format
        if not self._is_valid_url(self.product_url):
            errors.append(f"Invalid product URL format: {self.product_url}")
        
        if not self._is_valid_url(self.image_url):
            errors.append(f"Invalid image URL format: {self.image_url}")
        
        # Validate price
        if not self.price.validate():
            errors.append("Price validation failed")
        
        # Validate sizes (can be empty or contain valid entries)
        if self.available_sizes:
            for size in self.available_sizes:
                if not isinstance(size, str) or not size.strip():
                    errors.append(f"Invalid size format: {size}")
                    break
        
        # Validate colours
        for colour in self.available_colours:
            if not colour.validate():
                errors.append(f"Invalid colour: {colour}")
        
        # If no sizes or colours are found, log a warning but not necessarily an error
        if not self.available_sizes:
            logger.warning(f"Product {self.name} has no available sizes")
        
        if not self.available_colours:
            logger.warning(f"Product {self.name} has no available colours")
        
        is_valid = len(errors) == 0
        
        return is_valid, errors
    
    @staticmethod
    def _is_valid_url(url: str) -> bool:
        """Check if URL has basic valid format"""
        return isinstance(url, str) and (url.startswith("http://") or url.startswith("https://"))


# AC2: Reusable scraping function
class WebsiteScraper(ABC):
    """
    AC2: Abstract base class for website-specific scrapers
    Provides a reusable framework for scraping different websites
    """
    
    def __init__(self, name: str, base_url: str, timeout: int = 10):
        self.name = name
        self.base_url = base_url
        self.timeout = timeout
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create a session with retry strategy"""
        session = requests.Session()
        
        # AC3: Retry strategy for network failures
        retry_strategy = URLRetry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "HEAD"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set user agent to avoid being blocked
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        
        return session
    
    def fetch_url(self, url: str) -> Optional[str]:
        """
        AC3: Safely fetch URL with error handling
        """
        try:
            logger.info(f"[{self.name}] Fetching: {url}")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.Timeout:
            logger.error(f"[{self.name}] Timeout while fetching {url}")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"[{self.name}] Connection error while fetching {url}")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"[{self.name}] HTTP error {e.response.status_code} for {url}")
            return None
        except Exception as e:
            logger.error(f"[{self.name}] Unexpected error fetching {url}: {type(e).__name__}: {e}")
            return None
    
    @abstractmethod
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        """
        AC2: Abstract method to be implemented by specific website scrapers
        Should return a ScrapedProduct or None if scraping fails
        """
        pass
    
    @abstractmethod
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        """
        AC2: Abstract method to scrape multiple products from a category
        """
        pass
    
    def close(self):
        """Clean up session"""
        self.session.close()


class ScraperFactory:
    """Factory for creating website-specific scrapers"""
    
    _scrapers: Dict[str, type] = {}
    
    @classmethod
    def register(cls, retailer_name: str, scraper_class: type):
        """Register a scraper for a specific retailer"""
        cls._scrapers[retailer_name.lower()] = scraper_class
        logger.info(f"Registered scraper for {retailer_name}")
    
    @classmethod
    def get_scraper(cls, retailer_name: str) -> Optional[WebsiteScraper]:
        """AC2: Get a scraper instance for a specific retailer"""
        scraper_class = cls._scrapers.get(retailer_name.lower())
        if scraper_class is None:
            logger.warning(f"No scraper registered for {retailer_name}")
            return None
        return scraper_class()
    
    @classmethod
    def get_available_retailers(cls) -> List[str]:
        """Get list of available retailers"""
        return list(cls._scrapers.keys())


class ProductScraperService:
    """
    AC2: Main service for orchestrating product scraping
    Handles validation, error handling, and retry logic
    """
    
    def __init__(self):
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    def scrape_product_with_retry(
        self,
        retailer: str,
        product_url: str,
        max_attempts: Optional[int] = None
    ) -> Optional[ScrapedProduct]:
        """
        AC3: Scrape a product with retry logic and validation
        """
        if max_attempts is None:
            max_attempts = self.max_retries
        
        scraper = ScraperFactory.get_scraper(retailer)
        if scraper is None:
            logger.error(f"No scraper available for retailer: {retailer}")
            return None
        
        try:
            for attempt in range(1, max_attempts + 1):
                try:
                    logger.info(f"Attempt {attempt}/{max_attempts} to scrape {product_url}")
                    product = scraper.scrape_product(product_url)
                    
                    if product:
                        # AC3: Validate scraped product
                        is_valid, errors = product.validate_all()
                        
                        if is_valid:
                            logger.info(f"Successfully scraped product: {product.name}")
                            return product
                        else:
                            logger.warning(f"Product validation failed: {errors}")
                            if attempt < max_attempts:
                                import time
                                time.sleep(self.retry_delay)
                            continue
                    
                    if attempt < max_attempts:
                        import time
                        time.sleep(self.retry_delay)
                
                except Exception as e:
                    logger.error(
                        f"Attempt {attempt}/{max_attempts} failed for {product_url}: "
                        f"{type(e).__name__}: {e}"
                    )
                    if attempt < max_attempts:
                        import time
                        time.sleep(self.retry_delay)
            
            logger.error(f"Failed to scrape product after {max_attempts} attempts: {product_url}")
            return None
        
        finally:
            scraper.close()
    
    def scrape_products_batch(
        self,
        retailer: str,
        product_urls: List[str]
    ) -> Dict[str, Optional[ScrapedProduct]]:
        """
        AC2: Scrape multiple products from a retailer
        Returns mapping of URL to scraped product (or None if failed)
        """
        results = {}
        
        for url in product_urls:
            results[url] = self.scrape_product_with_retry(retailer, url)
        
        return results


# AC3: Custom exceptions for error handling
class ScraperException(Exception):
    """Base exception for scraper errors"""
    pass


class ValidationError(ScraperException):
    """Raised when product validation fails"""
    pass


class ScraperNotFoundError(ScraperException):
    """Raised when no scraper is available for a retailer"""
    pass


class NetworkError(ScraperException):
    """Raised when network requests fail"""
    pass
