"""
Tests for Web Scraper Service - KAN-27
Tests AC1, AC2, and AC3 implementations
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import List

from backend_api.scraper_service import (
    ScrapedProduct,
    ScrapedPrice,
    ScrapedColour,
    GarmentType,
    Gender,
    WebsiteScraper,
    ScraperFactory,
    ProductScraperService,
    ValidationError,
    ScraperNotFoundError,
)
from backend_api.scraper_implementations import (
    ZaraaScraper,
    H_MScraper,
    LystScraper,
    ShopStyleScraper,
)


# ============================================================================
# AC1 Tests: Define fields to be scraped
# ============================================================================

class TestAC1Fields:
    """Test AC1: Fields to be scraped"""
    
    def test_scraped_product_has_all_required_fields(self):
        """Verify all AC1 fields are defined in ScrapedProduct"""
        product = ScrapedProduct(
            name="Test Shirt",
            brand="TestBrand",
            retailer="TestRetailer",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0, currency="EUR"),
        )
        
        # AC1 fields
        assert product.name == "Test Shirt"  # name
        assert product.image_url == "https://example.com/image.jpg"  # image_url
        assert product.clothing_type == GarmentType.SHIRT  # clothing_type
        assert product.price.amount == 50.0  # price
        assert product.gender == Gender.FEMALE  # gender
        assert product.available_sizes == []  # size
        assert product.available_colours == []  # colours
    
    def test_scraped_product_with_all_variants(self):
        """Test ScrapedProduct with sizes and colours"""
        colours = [
            ScrapedColour(name="Red", hex="#FF0000"),
            ScrapedColour(name="Blue", hex="#0000FF"),
        ]
        
        product = ScrapedProduct(
            name="Jeans",
            brand="Levi's",
            retailer="TestStore",
            product_url="https://example.com/jeans",
            image_url="https://example.com/jeans.jpg",
            clothing_type=GarmentType.PANTS,
            gender=Gender.MALE,
            price=ScrapedPrice(amount=80.0, currency="EUR"),
            available_sizes=["XS", "S", "M", "L", "XL"],
            available_colours=colours,
        )
        
        assert product.available_sizes == ["XS", "S", "M", "L", "XL"]
        assert len(product.available_colours) == 2
        assert product.available_colours[0].name == "Red"
    
    def test_garment_type_enum_covers_required_types(self):
        """AC1: Verify garment types are defined"""
        required_types = [
            GarmentType.SHIRT,
            GarmentType.PANTS,
            GarmentType.DRESS,
            GarmentType.SKIRT,
            GarmentType.JACKET,
            GarmentType.SWEATER,
            GarmentType.SHOE,
            GarmentType.ACCESSORY,
        ]
        
        for garment_type in required_types:
            assert garment_type.value in ["shirt", "pants", "dress", "skirt", "jacket", "sweater", "shoe", "accessory"]
    
    def test_gender_enum_covers_required_values(self):
        """AC1: Verify gender values are defined"""
        required_genders = [Gender.MALE, Gender.FEMALE, Gender.UNISEX]
        
        for gender in required_genders:
            assert gender.value in ["male", "female", "unisex"]
    
    def test_price_with_sale_amount(self):
        """AC1: Test price field with optional sale amount"""
        price = ScrapedPrice(
            amount=100.0,
            currency="EUR",
            sale_amount=75.0
        )
        
        assert price.amount == 100.0
        assert price.sale_amount == 75.0
        assert price.currency == "EUR"


# ============================================================================
# AC2 Tests: Reusable scraping function
# ============================================================================

class TestAC2ReusableScrapers:
    """Test AC2: Reusable scraping function framework"""
    
    def test_scraper_factory_registration(self):
        """AC2: Test scraper factory can register and retrieve scrapers"""
        # Scrapers should be registered
        available = ScraperFactory.get_available_retailers()
        
        assert "zara" in available
        assert "h&m" in available
        assert "lyst" in available
        assert "shopstyle" in available
    
    def test_scraper_factory_get_scraper(self):
        """AC2: Test factory returns correct scraper instances"""
        zara_scraper = ScraperFactory.get_scraper("ZARA")
        assert isinstance(zara_scraper, ZaraaScraper)
        assert zara_scraper.name == "ZARA"
        
        lyst_scraper = ScraperFactory.get_scraper("Lyst")
        assert isinstance(lyst_scraper, LystScraper)
        assert lyst_scraper.name == "Lyst"
    
    def test_scraper_factory_unknown_retailer(self):
        """AC2: Test factory returns None for unknown retailer"""
        scraper = ScraperFactory.get_scraper("UnknownStore")
        assert scraper is None
    
    def test_website_scraper_base_class_abstract_methods(self):
        """AC2: Test WebsiteScraper abstract methods must be implemented"""
        # Cannot instantiate abstract class
        with pytest.raises(TypeError):
            WebsiteScraper(name="Test", base_url="https://example.com")
    
    def test_scraper_session_creation(self):
        """AC2: Test scraper creates HTTP session with retry strategy"""
        scraper = ZaraaScraper()
        
        assert scraper.session is not None
        assert scraper.timeout == 10
        assert scraper.session.headers.get("User-Agent") is not None
    
    @patch('backend_api.scraper_service.requests.Session.get')
    def test_scraper_fetch_url_success(self, mock_get):
        """AC2: Test successful URL fetching"""
        mock_response = Mock()
        mock_response.text = "<html>Test</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        scraper = ZaraaScraper()
        result = scraper.fetch_url("https://example.com/product")
        
        assert result == "<html>Test</html>"
        mock_get.assert_called_once()
    
    @patch('backend_api.scraper_service.requests.Session.get')
    def test_scraper_fetch_url_timeout(self, mock_get):
        """AC2: Test timeout handling"""
        import requests
        mock_get.side_effect = requests.exceptions.Timeout()
        
        scraper = ZaraaScraper()
        result = scraper.fetch_url("https://example.com/product")
        
        assert result is None
    
    def test_product_scraper_service_initialization(self):
        """AC2: Test ProductScraperService initialization"""
        service = ProductScraperService()
        
        assert service.max_retries == 3
        assert service.retry_delay == 2
    
    @patch.object(ZaraaScraper, 'scrape_product')
    def test_scraper_service_scrape_product_with_retry(self, mock_scrape):
        """AC2: Test scraper service uses retry logic"""
        product = ScrapedProduct(
            name="Test",
            brand="Brand",
            retailer="ZARA",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0)
        )
        
        mock_scrape.return_value = product
        
        service = ProductScraperService()
        result = service.scrape_product_with_retry("ZARA", "https://example.com/product")
        
        assert result is not None
        assert result.name == "Test"


# ============================================================================
# AC3 Tests: Validation and error handling
# ============================================================================

class TestAC3Validation:
    """Test AC3: Validation and error handling"""
    
    def test_product_validation_success(self):
        """AC3: Test valid product passes validation"""
        product = ScrapedProduct(
            name="Valid Product",
            brand="Brand",
            retailer="Store",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
        )
        
        is_valid, errors = product.validate_all()
        
        assert is_valid is True
        assert errors == []
    
    def test_product_validation_missing_name(self):
        """AC3: Test validation fails with missing name"""
        product = ScrapedProduct(
            name="",
            brand="Brand",
            retailer="Store",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
        )
        
        is_valid, errors = product.validate_all()
        
        assert is_valid is False
        assert any("name" in e.lower() for e in errors)
    
    def test_product_validation_invalid_urls(self):
        """AC3: Test validation detects invalid URLs"""
        product = ScrapedProduct(
            name="Product",
            brand="Brand",
            retailer="Store",
            product_url="invalid-url",
            image_url="also-invalid",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
        )
        
        is_valid, errors = product.validate_all()
        
        assert is_valid is False
        assert any("url" in e.lower() for e in errors)
    
    def test_price_validation_negative_amount(self):
        """AC3: Test price validation rejects negative amounts"""
        price = ScrapedPrice(amount=-50.0, currency="EUR")
        
        is_valid = price.validate()
        assert is_valid is False
    
    def test_price_validation_sale_above_regular(self):
        """AC3: Test price validation detects sale price higher than regular"""
        price = ScrapedPrice(
            amount=50.0,
            currency="EUR",
            sale_amount=100.0
        )
        
        is_valid = price.validate()
        assert is_valid is False
    
    def test_colour_validation_valid(self):
        """AC3: Test colour validation"""
        colour = ScrapedColour(name="Red", hex="#FF0000")
        
        is_valid = colour.validate()
        assert is_valid is True
    
    def test_colour_validation_invalid_name(self):
        """AC3: Test colour validation fails with invalid name"""
        colour = ScrapedColour(name="", hex="#FF0000")
        
        is_valid = colour.validate()
        assert is_valid is False
    
    def test_scraper_service_handles_validation_errors(self):
        """AC3: Test scraper service validates scraped products"""
        service = ProductScraperService()
        
        # Mock a scraper that returns invalid product
        invalid_product = ScrapedProduct(
            name="",  # Invalid: empty name
            brand="Brand",
            retailer="Store",
            product_url="not-a-url",  # Invalid URL
            image_url="image",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=-10.0),  # Invalid: negative price
        )
        
        with patch.object(ZaraaScraper, 'scrape_product', return_value=invalid_product):
            result = service.scrape_product_with_retry("ZARA", "https://example.com")
            
            # Should return None due to validation failure
            assert result is None
    
    def test_scraper_retry_on_validation_failure(self):
        """AC3: Test scraper retries on validation failure"""
        service = ProductScraperService()
        
        # First attempt returns invalid, second returns valid
        invalid_product = ScrapedProduct(
            name="",
            brand="Brand",
            retailer="Store",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
        )
        
        valid_product = ScrapedProduct(
            name="Valid Product",
            brand="Brand",
            retailer="Store",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
        )
        
        call_count = [0]
        
        def scraper_side_effect(url):
            call_count[0] += 1
            if call_count[0] == 1:
                return invalid_product
            else:
                return valid_product
        
        with patch.object(ZaraaScraper, 'scrape_product', side_effect=scraper_side_effect):
            result = service.scrape_product_with_retry("ZARA", "https://example.com/product", max_attempts=2)
            
            # After retry, should get valid product
            assert result is not None
            assert result.name == "Valid Product"
    
    def test_batch_scraping_with_mixed_results(self):
        """AC3: Test batch scraping handles mixed success/failure"""
        service = ProductScraperService()
        
        products = [
            ScrapedProduct(
                name="Product 1",
                brand="Brand",
                retailer="Store",
                product_url="https://example.com/1",
                image_url="https://example.com/1.jpg",
                clothing_type=GarmentType.SHIRT,
                gender=Gender.FEMALE,
                price=ScrapedPrice(amount=50.0),
            ),
            ScrapedProduct(
                name="Product 2",
                brand="Brand",
                retailer="Store",
                product_url="https://example.com/2",
                image_url="https://example.com/2.jpg",
                clothing_type=GarmentType.PANTS,
                gender=Gender.MALE,
                price=ScrapedPrice(amount=80.0),
            ),
        ]
        
        def scraper_side_effect(url):
            if "1" in url:
                return products[0]
            return products[1]
        
        with patch.object(ZaraaScraper, 'scrape_product', side_effect=scraper_side_effect):
            results = service.scrape_products_batch(
                "ZARA",
                ["https://example.com/1", "https://example.com/2"]
            )
            
            assert len(results) == 2
            assert results["https://example.com/1"].name == "Product 1"
            assert results["https://example.com/2"].name == "Product 2"
    
    def test_error_handling_with_missing_values(self):
        """AC3: Test error handling for missing optional values"""
        product = ScrapedProduct(
            name="Product",
            brand="Brand",
            retailer="Store",
            product_url="https://example.com/product",
            image_url="https://example.com/image.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(amount=50.0),
            available_sizes=[],  # No sizes
            available_colours=[],  # No colours
            material=None,  # No material
        )
        
        is_valid, errors = product.validate_all()
        
        # Should be valid even with missing optional fields
        assert is_valid is True
        assert errors == []


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegration:
    """Integration tests for complete scraping workflow"""
    
    def test_end_to_end_scraping_workflow(self):
        """Integration: Complete scraping workflow"""
        service = ProductScraperService()
        
        # Create a mock successful scrape
        expected_product = ScrapedProduct(
            name="Premium Shirt",
            brand="FashionBrand",
            retailer="Lyst",
            product_url="https://www.lyst.com/products/shirt",
            image_url="https://www.lyst.com/products/shirt.jpg",
            clothing_type=GarmentType.SHIRT,
            gender=Gender.FEMALE,
            price=ScrapedPrice(
                amount=79.99,
                currency="EUR",
                sale_amount=59.99
            ),
            available_sizes=["XS", "S", "M", "L", "XL"],
            available_colours=[
                ScrapedColour(name="Black", hex="#000000"),
                ScrapedColour(name="White", hex="#FFFFFF"),
            ],
            material="Cotton 100%",
        )
        
        with patch.object(LystScraper, 'scrape_product', return_value=expected_product):
            result = service.scrape_product_with_retry(
                "Lyst",
                "https://www.lyst.com/products/shirt"
            )
            
            assert result is not None
            assert result.brand == "FashionBrand"
            assert result.available_sizes == ["XS", "S", "M", "L", "XL"]
            assert result.price.sale_amount == 59.99
            assert len(result.available_colours) == 2
