# KAN-27: Web Scraper for Fashion E-commerce Products

## Overview
KAN-27 implements a comprehensive web scraping solution for the DrawYourFit application. This feature allows automated collection of fashion product data from multiple e-commerce retailers and fashion aggregation sites.

## Acceptance Criteria Implementation

### AC1: Define Fields to be Scraped ✅

The following fields are scraped from fashion products:

#### Core Product Information
- **Product Name** (`name`): Name of the clothing item
- **Brand** (`brand`): Manufacturer/brand name
- **Retailer** (`retailer`): The store selling the product
- **Product URL** (`product_url`): Direct link to product page
- **Image URL** (`image_url`): Primary product image

#### Clothing Specifications
- **Clothing Type** (`clothing_type`): Category (shirt, pants, dress, jacket, shoe, etc.)
- **Gender** (`gender`): Target gender (male, female, unisex)
- **Material** (`material`): Fabric composition
- **Garment Subtype** (`garment_subtype`): Specific variant

#### Pricing
- **Price Amount** (`price.amount`): Base price
- **Price Currency** (`price.currency`): Currency code
- **Sale Amount** (`price.sale_amount`): Discounted price (optional)

#### Product Variants
- **Available Sizes** (`available_sizes`): List of sizes in stock
- **Available Colours** (`available_colours`): List of colors with optional hex codes

### Field Mapping to Database

```
ScrapedProduct Fields → Django Models
├── name, brand, clothing_type, gender → Product
├── available_sizes → Size (FK to Product)
├── available_colours → Colour (FK to Product)
└── price, retailer, urls, material → Product
```

---

### AC2: Reusable Function Framework ✅

#### Architecture

The scraper follows a **plugin-based architecture** allowing easy addition of new retailers:

```
ProductScraperService
├── ScraperFactory (registry pattern)
│   └── {retailer_name} → WebsiteScraper instance
├── WebsiteScraper (abstract base class)
│   ├── fetch_url()
│   ├── scrape_product()
│   ├── scrape_product_list()
│   └── session management with retry
└── ScraperFactory.register() for new retailers
```

#### Supported Retailers

1. **ZARA** - High-end fashion
2. **H&M** - Mass-market clothing
3. **Lyst** - Fashion aggregator (thousands of retailers)
4. **ShopStyle** - Fashion aggregator (similar to Lyst)

#### Adding New Retailers

To add a new retailer (e.g., ASOS):

```python
# 1. Create a scraper class
class ASO SScraper(WebsiteScraper):
    def __init__(self):
        super().__init__(name="ASOS", base_url="https://www.asos.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        # Implement site-specific scraping
        pass
    
    def scrape_product_list(self, category_url: str) -> List[Optional[ScrapedProduct]]:
        # Implement category scraping
        pass

# 2. Register the scraper
ScraperFactory.register("ASOS", ASOSScraper)
```

#### Reusable Components

- **HTTP Session Management**: Built-in retry strategy for network resilience
- **Price Parsing**: Handles multiple currency formats (€, $, £, ¥)
- **URL Validation**: Checks URL format validity
- **HTML Parsing**: BeautifulSoup-based extraction helpers
- **Batch Processing**: Scrape multiple products efficiently

---

### AC3: Validation and Error Handling ✅

#### Validation Strategy

**Multi-level validation** ensures data quality:

1. **Field-level Validation** (ScrapedColour, ScrapedPrice)
   - Type checking
   - Range validation (prices > 0)
   - Format validation (URLs, hex codes)

2. **Product-level Validation** (ScrapedProduct)
   - Required fields check
   - URL format validation
   - Price sanity checks
   - Optional field handling

3. **Service-level Validation**
   - Automatic retry on validation failure
   - Batch error collection

#### Error Handling

**AC3 Error Categories:**

1. **Network Errors**
   - Timeout (automatic retry)
   - Connection error (automatic retry)
   - HTTP errors (logging + fallback)

2. **Data Validation Errors**
   - Missing required fields
   - Invalid price (negative, sale > regular)
   - Malformed URLs
   - Invalid hex colors

3. **Missing Values**
   - No sizes available: Allowed, logged as warning
   - No colors available: Allowed, logged as warning
   - Missing optional fields: Validation passes

#### Retry Logic

```python
# Automatic retry with exponential backoff
service.scrape_product_with_retry(
    retailer="Lyst",
    product_url="https://...",
    max_attempts=3  # Default retry count
)

# On validation failure → retries up to max_attempts
# On network failure → automatic retry by HTTP adapter
```

---

## Project Structure

```
backend/
├── backend_api/
│   ├── scraper_service.py          # AC2: Core framework
│   ├── scraper_implementations.py  # AC2: Retailer-specific scrapers
│   └── ...
├── api_app/
│   ├── models.py                   # Django ORM models
│   ├── scraper_integration.py      # AC1: Database integration
│   └── management/
│       └── commands/
│           └── scrape_products.py  # CLI interface
└── tests/
    └── test_scraper_service.py    # AC1, AC2, AC3 tests
```

---

## Usage

### 1. Command Line Interface

**Scrape a single product:**
```bash
python manage.py scrape_products \
    --retailer Lyst \
    --url "https://www.lyst.com/products/shirt-123"
```

**Scrape multiple products:**
```bash
python manage.py scrape_products \
    --retailer ShopStyle \
    --urls \
        "https://www.shopstyle.com/products/shirt" \
        "https://www.shopstyle.com/products/pants" \
        "https://www.shopstyle.com/products/dress"
```

**Scrape from file:**
```bash
python manage.py scrape_products \
    --retailer Lyst \
    --file urls.txt
```

**Dry run (validation without saving):**
```bash
python manage.py scrape_products \
    --retailer ZARA \
    --url "https://..." \
    --dry-run
```

**Verbose output:**
```bash
python manage.py scrape_products \
    --retailer "H&M" \
    --url "https://..." \
    --verbose
```

### 2. Python API

**Single product scraping:**
```python
from api_app.scraper_integration import ScraperDatabaseIntegration

integration = ScraperDatabaseIntegration()
product = integration.scrape_and_save_product(
    retailer="Lyst",
    product_url="https://www.lyst.com/products/..."
)

if product:
    print(f"Saved: {product.product_name} by {product.brand}")
```

**Batch scraping:**
```python
results = integration.scrape_and_save_batch(
    retailer="ShopStyle",
    product_urls=[
        "https://www.shopstyle.com/products/...",
        "https://www.shopstyle.com/products/...",
    ]
)

print(f"Success: {len(results['successful'])}")
print(f"Failed: {len(results['failed'])}")
```

**Batch scraping with sync class:**
```python
from api_app.scraper_integration import RetailerProductSync

sync = RetailerProductSync()
results = sync.sync_all_retailers({
    'Lyst': ['url1', 'url2', ...],
    'ShopStyle': ['url3', 'url4', ...],
})

summary = sync.get_sync_summary(results)
print(f"Success rate: {summary['success_rate']:.1f}%")
```

### 3. Direct Service Usage

```python
from backend_api.scraper_service import ProductScraperService

service = ProductScraperService()

# Scrape with retry
product = service.scrape_product_with_retry(
    retailer="ZARA",
    product_url="https://www.zara.com/products/...",
    max_attempts=3
)

# Batch scrape
results = service.scrape_products_batch(
    retailer="H&M",
    product_urls=[...]
)
```

---

## Data Flow

### Scraping → Validation → Database

```
1. SCRAPING
   ├── Fetch HTML from retailer
   ├── Parse with BeautifulSoup
   ├── Extract fields → ScrapedProduct
   └── Return or retry on network error

2. VALIDATION (AC3)
   ├── Check required fields
   ├── Validate URLs
   ├── Validate prices
   ├── Validate colors/sizes
   └── Log warnings for missing optional fields

3. DATABASE SAVE (AC1)
   ├── Create Product record
   ├── Create Size records (FK)
   ├── Create Colour records (FK)
   └── Return saved Product instance
```

---

## Database Schema

### Product Table
Stores main product information:
- `id` (UUID, PK)
- `brand`, `product_name`, `garment_type`, `gender`
- `price_amount`, `price_currency`, `sale_amount`
- `retailer`, `product_url`, `image_url`, `material`
- `created_at` (auto timestamp)

### Size Table
Stores available sizes (many-to-one with Product):
- `id` (PK)
- `product_id` (FK)
- `size` (text)

### Colour Table
Stores available colors (many-to-one with Product):
- `id` (PK)
- `product_id` (FK)
- `name` (text)
- `hex` (optional, text)

---

## Error Handling Examples

### Example 1: Network Error → Auto-Retry

```python
# Initial attempt fails (timeout)
# → Automatically retries after 2 seconds
# → Retry succeeds
# → Returns product
```

### Example 2: Validation Failure → Retry

```python
# Attempt 1: Scrapes product, validation fails (missing price)
# → Retries after 2 seconds
# → Attempt 2: Successful scrape and validation
# → Returns product
```

### Example 3: Persistent Failure

```python
# All 3 attempts fail
# → Returns None
# → Error logged with details
# → URL added to failed list in batch results
```

### Example 4: Partial Batch

```python
# Batch of 10 URLs
# → 8 successful saves
# → 2 failed (validation or network)
# → Returns: {
#     'successful': [Product, Product, ...],
#     'failed': ['url1', 'url2'],
#     'total': 10
# }
```

---

## Testing

### Run Tests

```bash
# All scraper tests
pytest backend/tests/test_scraper_service.py

# AC1 tests only
pytest backend/tests/test_scraper_service.py::TestAC1Fields

# AC2 tests only
pytest backend/tests/test_scraper_service.py::TestAC2ReusableScrapers

# AC3 tests only
pytest backend/tests/test_scraper_service.py::TestAC3Validation

# Integration tests
pytest backend/tests/test_scraper_service.py::TestIntegration
```

### Test Coverage

- **AC1 Fields**: Field definitions, enums, data models
- **AC2 Scrapers**: Factory pattern, registration, base class, session management
- **AC3 Validation**: Product validation, price validation, error handling, retry logic
- **Integration**: End-to-end scraping and database saving

---

## Configuration

### HTTP Timeout

Default: 10 seconds

```python
scraper = LystScraper(timeout=15)  # Custom timeout
```

### Retry Strategy

- Max retries: 3 (configurable)
- Retry delay: 2 seconds
- Retryable HTTP codes: 429, 500, 502, 503, 504

### User Agent

The scraper includes a realistic User-Agent header to avoid being blocked by retailers.

---

## Performance Considerations

### Batch Processing

For large-scale scraping:

```python
from api_app.scraper_integration import RetailerProductSync

# Process 1000s of products efficiently
sync = RetailerProductSync()
results = sync.sync_all_retailers({
    'Lyst': urls_list,  # Can be hundreds
    'ShopStyle': urls_list,
})
```

### Database Optimization

- Uses Django atomic transactions
- Bulk creates for sizes and colors
- Indexes on `garment_type` and `gender` for faster queries

---

## Logging

Enable detailed logging:

```python
import logging

logger = logging.getLogger('backend_api')
logger.setLevel(logging.DEBUG)
```

Log levels:
- **INFO**: Successful operations, product saves
- **WARNING**: Validation issues, missing optional fields
- **ERROR**: Network failures, database errors, scraping failures
- **DEBUG**: URL fetches, HTML parsing details

---

## Future Enhancements

1. **Celery Integration**: Async scraping tasks
2. **API Endpoint**: REST API for triggering scrapes
3. **Scheduled Sync**: Periodic product updates
4. **Product Matching**: Link scraped products with existing inventory
5. **Price Tracking**: Monitor price changes over time
6. **More Retailers**: AliExpress, Amazon Fashion, etc.
7. **Advanced Parsing**: ML-based attribute extraction
8. **Image Caching**: Download and store product images locally

---

## Dependencies

```
requests>=2.28.0
beautifulsoup4>=4.11.0
django>=4.0
pytest>=7.0
```

---

## Support

For issues or questions about KAN-27:
1. Check the test files for usage examples
2. Review error logs for validation details
3. Use `--verbose` flag for debugging
4. Check Django logs for database errors

---

## Acceptance Criteria Checklist

- [x] **AC1**: All fields defined (name, brand, price, size, color, gender, type, image_url)
- [x] **AC2**: Reusable scraper framework with factory pattern
- [x] **AC2**: Support for Lyst and ShopStyle
- [x] **AC2**: Easy addition of new retailers
- [x] **AC3**: Comprehensive validation (required fields, URL format, price range)
- [x] **AC3**: Error handling (network retry, validation retry)
- [x] **AC3**: Missing value handling (logs warnings, still saves when possible)
- [x] **AC3**: Database integration using existing Product/Size/Colour models
- [x] **Tests**: Full coverage of AC1, AC2, AC3
- [x] **CLI**: Management command for manual scraping
- [x] **Documentation**: Complete usage guide

---

Generated for DrawYourFit KAN-27 | Branch: KAN-27 | Date: 2026-05-03
