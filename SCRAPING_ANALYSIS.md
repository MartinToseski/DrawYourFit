# Scraping Architecture Analysis

## Overview
The project implements a **scalable, modular web scraping system** for fashion e-commerce retailers with proper validation and database integration. It follows design patterns like Factory Pattern and Abstract Base Classes for extensibility.

---

## Architecture Layers

### 1. **Service Layer** (`backend_api/scraper_service.py`)
Defines the core scraping framework and abstractions.

#### Key Components:

**WebsiteScraper (Abstract Base Class)**
- Base class for all retailer-specific scrapers
- Provides common utilities:
  - `fetch_url()` - HTTP request with retry logic
  - `_extract_text()` - CSS selector-based text extraction
  - `_parse_price()` - Price parsing with currency detection
  - `_extract_sizes()` - Size extraction from HTML
  - `_extract_colours()` - Color variant extraction
  - `_detect_clothing_type()` - URL-based garment classification
  - `_detect_gender()` - URL-based gender detection

**Data Models (Dataclasses)**

```
ScrapedProduct:
├── name (str) - Product name
├── brand (str) - Brand name
├── retailer (str) - Retailer name
├── product_url (str) - Product page URL
├── image_url (str) - Image URL
├── clothing_type (GarmentType enum) - shirt, pants, dress, etc.
├── gender (Gender enum) - male, female, unisex
├── price (ScrapedPrice)
│   ├── amount (float)
│   └── currency (str) - EUR, USD, GBP, etc.
├── available_sizes (List[str])
├── available_colours (List[ScrapedColour])
│   └── name, hex (optional)
├── material (str, optional)
├── garment_subtype (str, optional)
└── scrape_timestamp (datetime)
```

**Validation (AC3 - Acceptance Criteria)**
- `validate_all()` method ensures:
  - Required fields present (name, brand, URL, image)
  - URL format validity
  - Price validation (positive numeric)
  - At least one size defined
  - Colour data integrity

**ScraperFactory**
- Registry pattern for retailer scrapers
- `register_scraper()` - Register new scraper implementations
- `get_scraper()` - Get scraper by retailer name
- `get_available_retailers()` - List supported retailers

**ProductScraperService**
- Orchestrates scraping with retry logic
- `scrape_product_with_retry()` - Single product with 3 retries
- `scrape_products_batch()` - Batch scraping with result dictionary

---

### 2. **Retailer-Specific Implementations** (`backend_api/scraper_implementations.py`)

#### ZARA Scraper
```python
class ZaraScraper(WebsiteScraper):
    - Extracts product info from meta tags (og:title, product:price:amount)
    - Fallback to HTML parsing (BeautifulSoup)
    - Detects garment type and gender from URL patterns
    - Example: /woman/dresses-l... → Gender.FEMALE, GarmentType.DRESS
    - Supports size and color extraction
```

#### H&M Scraper
```python
class H_MScraper(WebsiteScraper):
    - Similar meta tag extraction
    - Standard sizes: XS, S, M, L, XL
    - Product URL patterns: /en_us/productpage.{id}.html
```

#### ShopStyle Scraper
```python
class ShopStyleScraper(WebsiteScraper):
    - JSON-LD structured data extraction
    - Handles API-like responses
    - More reliable than HTML parsing
```

**Extension Pattern:**
To add a new retailer:
```python
class NewRetailerScraper(WebsiteScraper):
    def __init__(self):
        super().__init__(name="NewRetailer", base_url="https://example.com")
    
    def scrape_product(self, product_url: str) -> Optional[ScrapedProduct]:
        # Implement HTML/API parsing
        # Extract required fields
        # Validate and return ScrapedProduct
        pass
    
    # Register in factory
    ScraperFactory.register_scraper("newretailer", NewRetailerScraper)
```

---

### 3. **Database Integration** (`api_app/scraper_integration.py`)

**ScraperDatabaseIntegration** class handles:

1. **Single Product Flow**
   ```
   scrape_and_save_product(retailer, url)
   → Scrape with retry
   → Validate
   → Save to DB
   → Return Product instance
   ```

2. **Batch Flow**
   ```
   scrape_and_save_batch(retailer, [urls])
   → Scrape all products
   → Validate each
   → Save to DB
   → Return results dict {successful: [], failed: []}
   ```

3. **Database Models**
   - **Product** - Main product record
   - **Size** - Related sizes (FK to Product)
   - **Colour** - Related colors (FK to Product)
   - Uses Django ORM with transaction management

---

### 4. **Management Command** (`api_app/management/commands/scrape_products.py`)

**CLI Interface**

```bash
# Single URL
python manage.py scrape_products --retailer ShopStyle --url https://...

# Multiple URLs
python manage.py scrape_products --retailer ShopStyle --urls url1 url2 url3

# From file (one URL per line)
python manage.py scrape_products --retailer ZARA --file urls.txt

# Dry run (validate without saving)
python manage.py scrape_products --retailer H&M --file hm_urls.txt --dry-run

# Verbose logging
python manage.py scrape_products --retailer ZARA --urls https://... https://... --verbose
```

**Features:**
- Retailer validation (uppercase normalization)
- URL collection from 2 sources
- Dry-run mode for testing
- Verbose logging option
- Error handling and user feedback

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ INPUT SOURCES                                                   │
├─────────────────────────────────────────────────────────────────┤
│ 1. URL(s) via CLI (--urls)     │ 2. File (urls.txt)           │
│ 3. CSV Import (seed cmd)       │                              │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ scrape_products MANAGEMENT COMMAND                              │
├─────────────────────────────────────────────────────────────────┤
│ • Validate retailer name                                        │
│ • Collect URLs from sources                                     │
│ • Call ScraperDatabaseIntegration                              │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ ScraperDatabaseIntegration                                      │
├─────────────────────────────────────────────────────────────────┤
│ scrape_and_save_batch(retailer, urls)                         │
│ ├─ Loop through each URL                                       │
│ └─ For each URL: scrape_and_save_product()                   │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ ProductScraperService                                           │
├─────────────────────────────────────────────────────────────────┤
│ scrape_product_with_retry(retailer, url, max_attempts=3)      │
│ ├─ Get scraper from ScraperFactory                           │
│ ├─ Attempt to scrape (retry on failure)                      │
│ ├─ Return ScrapedProduct dataclass                           │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ Retailer-Specific Scraper (e.g., ZaraScraper)                 │
├─────────────────────────────────────────────────────────────────┤
│ scrape_product(product_url)                                    │
│ ├─ fetch_url(product_url) - HTTP request with HTTPAdapter    │
│ ├─ Parse with BeautifulSoup                                  │
│ ├─ Extract fields using CSS selectors                        │
│ ├─ _parse_price(), _extract_sizes(), _detect_gender()       │
│ ├─ Validate data                                             │
│ └─ Return ScrapedProduct or None                             │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ VALIDATION (AC3)                                                │
├─────────────────────────────────────────────────────────────────┤
│ ScrapedProduct.validate_all()                                 │
│ ├─ Check required fields                                      │
│ ├─ Validate URLs                                             │
│ ├─ Validate price (positive numeric)                         │
│ ├─ Validate sizes (at least 1)                              │
│ ├─ Validate colours                                          │
│ └─ Return (is_valid, errors_list)                           │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼ (if valid)
┌─────────────────────────────────────────────────────────────────┐
│ DATABASE SAVE                                                   │
├─────────────────────────────────────────────────────────────────┤
│ _save_product_to_db(scraped_product)                          │
│ ├─ Create/Update Product record                              │
│ ├─ Create Size records                                       │
│ ├─ Create Colour records                                     │
│ ├─ Transaction management                                    │
│ └─ Duplicate handling                                        │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ API ENDPOINT                                                    │
├─────────────────────────────────────────────────────────────────┤
│ /api/products/                                                 │
│ ├─ GET - List all products                                    │
│ ├─ POST - Create new product                                 │
│ └─ [Search/Filter endpoints]                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Design Patterns

### 1. **Factory Pattern** (ScraperFactory)
- Centralized scraper registration
- Dynamic retailer lookup
- Easy to add new retailers

### 2. **Strategy Pattern** (WebsiteScraper subclasses)
- Each retailer has its own parsing strategy
- Interchangeable implementations
- Common interface via base class

### 3. **Template Method Pattern**
- Base `WebsiteScraper` provides template with helper methods
- Subclasses implement `scrape_product()` specifics
- Shared utilities: HTTP fetching, price parsing, etc.

### 4. **Dataclass-based Validation**
- Type-safe data representation
- Built-in validation via `validate_all()`
- Clear field documentation

### 5. **Retry Logic**
- Automatic retry on HTTP failures
- Configurable max attempts (default: 3)
- Backoff strategy via URLRetry

---

## HTTP Request Handling

**Session Configuration** (HTTPAdapter + URLRetry):
```python
session = requests.Session()
adapter = HTTPAdapter(
    max_retries=Retry(
        total=3,              # Total retries
        backoff_factor=0.5,   # Exponential backoff
        status_forcelist=[429, 500, 502, 503, 504]
    )
)
session.mount('http://', adapter)
session.mount('https://', adapter)

# Request with headers to avoid blocking
headers = {
    'User-Agent': 'Mozilla/5.0...'
}
response = session.get(url, headers=headers, timeout=15)
```

---

## CSV Import Flow

**Alternative to web scraping:** Import existing product data

```bash
python manage.py seed_products_1000 --csv products.csv
```

**CSV Format:**
```csv
name,brand,price,currency,retailer,product_url,image_url,garment_type,gender,material,sizes
"Nike T-Shirt","Nike","29.99","USD","Nike","https://...","https://...","shirt","male","cotton","S|M|L|XL"
```

- Sizes use `|` or comma delimiters
- Price must be numeric
- Brand and sizes are required
- Direct database insert (bypasses web scraping)

---

## Error Handling Strategy

1. **Scraping Errors**: Logged, retry with backoff
2. **Parsing Errors**: BeautifulSoup exceptions caught, return None
3. **Validation Errors**: Detailed error list returned
4. **Database Errors**: Transaction rollback on integrity errors
5. **URL Format Errors**: Validated before scraping

**Logging Levels:**
- `DEBUG` - Detailed parsing steps (with `--verbose`)
- `INFO` - Successfully scraped/saved products
- `WARNING` - Validation issues, missing optional fields
- `ERROR` - Failed scrapes, database errors

---

## Performance Optimizations

1. **Batch Processing**: Scrape multiple products efficiently
2. **HTTP Connection Pooling**: Reuse TCP connections
3. **Timeout Management**: 15-second timeout per request
4. **Selective Retries**: Only retry on specific status codes (429, 5xx)
5. **Database Transactions**: Atomic writes for batch operations

---

## Current Supported Retailers

- **ZARA** - Meta tag + HTML parsing
- **H&M** - Meta tag + HTML parsing  
- **ShopStyle** - JSON-LD + API responses
- (More can be added by implementing `WebsiteScraper` subclass)

---

## Testing & Validation

**Dry-run Mode**:
```bash
python manage.py scrape_products --retailer H&M --file hm_urls.txt --dry-run
```
- Scrapes and validates without saving
- Shows what would be imported
- Useful for testing URL files or new scrapers

**Test Files**:
- `tests/test_scraper_service.py` - Service layer tests
- `tests/test_products_endpoint.py` - API endpoint tests
- `api_app/tests/test_products_endpoint.py` - Django tests

---

## Acceptance Criteria Implementation

| AC # | Description | Implementation |
|------|-------------|-----------------|
| **AC1** | Define fields to scrape | `ScrapedProduct` dataclass with: image_url, clothing_type, price, size, name, colours, gender |
| **AC2** | Reusable scraping function | `WebsiteScraper` base class + retailer implementations (ZARA, H&M, ShopStyle) |
| **AC3** | Validation & error handling | `validate_all()` method with comprehensive error list + logging |

---

## Usage Summary

```bash
# Scrape from file
python manage.py scrape_products --retailer ZARA --file zara_urls.txt

# Scrape multiple URLs from CLI
python manage.py scrape_products --retailer ShopStyle \
    --urls https://www.shopstyle.com/p/... https://www.shopstyle.com/p/... \
    --verbose

# Validate without saving
python manage.py scrape_products --retailer H&M --file hm_urls.txt --dry-run

# View saved products
python manage.py runserver
# Then visit: http://127.0.0.1:8000/api/products/

# Import from CSV instead
python manage.py seed_products_1000 --csv real_scraped_products.csv
```

---

## Extensibility Notes

To add a new retailer:

1. **Create scraper class** in `backend_api/scraper_implementations.py`
2. **Implement `scrape_product()`** method
3. **Add extraction helpers** for that site's HTML/API structure
4. **Register with factory** in module `__init__` or directly
5. **Test** with `--dry-run` before production use

The architecture supports adding retailers without modifying core logic!
