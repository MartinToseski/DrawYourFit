# Getting Real Product Data for DrawYourFit

## Problem Summary
Direct web scraping from major retailers (ASOS, Lyst, H&M) is challenging due to anti-scraping measures. We've developed multiple approaches to get real product data.

## Solutions Overview

### ✅ Option 1: Realistic Synthetic Data (FAST & RELIABLE)
**Best for:** Development, testing, UI mockups

```bash
cd backend
python _simple_seed_1000.py
```

**Pros:**
- ✅ Instant results (no network delays)
- ✅ 1000 realistic products with 30+ real brands
- ✅ All required fields (sizes, prices, images)
- ✅ No anti-scraping issues
- ✅ Consistent, reproducible data

**Data included:**
- Brands: Nike, Adidas, ZARA, Gucci, Patagonia, etc.
- Prices: $19 - $650 (realistic range)
- Sizes: Proper sizing for each garment type
- Types: Shirts, pants, dresses, jackets, shoes, etc.

---

### ✅ Option 2: Real Data via CSV Import (RECOMMENDED for production)
**Best for:** Using actual retailer product data

**Step 1: Create CSV file**

Format your product data in `products.csv`:
```csv
name,brand,price,currency,retailer,product_url,image_url,garment_type,gender,material,sizes
Nike Air Force 1,Nike,89.99,USD,Nike.com,https://nike.com/air-force-1,https://image.jpg,shoe,unisex,Leather,6|7|8|9|10|11|12|13
ZARA T-Shirt,ZARA,25.99,USD,ZARA,https://zara.com/tshirt,https://image.jpg,shirt,male,Cotton,XS|S|M|L|XL|XXL
```

**Step 2: Import to database**
```bash
cd backend
python manage.py seed_products_1000 --csv products.csv
```

**CSV Field Guide:**
- `name`: Product name (max 400 chars)
- `brand`: Brand name (required, not "Unknown")
- `price`: Numeric price (e.g., 89.99)
- `currency`: ISO code (USD, EUR, GBP, JPY, etc.)
- `retailer`: Store name (Nike.com, ZARA, H&M, etc.)
- `product_url`: Full URL to product page
- `image_url`: Full URL to product image
- `garment_type`: shirt | pants | dress | jacket | sweater | shoe | accessory | other
- `gender`: male | female | unisex
- `material`: Cotton, Polyester, Wool, Leather, etc.
- `sizes`: Pipe-separated (6|7|8|9|10) or comma-separated

**Example of different size formats:**
```
Shoes: 6|7|8|9|10|11|12|13
Clothing: XS|S|M|L|XL|XXL
Pants: 28|30|32|34|36|38
Accessories: One Size
```

**Sample file available at:** `sample_products.csv`

---

### ⚠️ Option 3: Web Scraping (Limited success)
**Best for:** Specific product URLs you've manually verified

```bash
# Single product
python manage.py scrape_products --retailer Nike --url https://nike.com/product

# Multiple products
python manage.py scrape_products --retailer Adidas --urls url1 url2 url3

# From file
python manage.py scrape_products --retailer Uniqlo --file urls.txt
```

**Supported retailers:**
- Nike
- Adidas
- ZARA (limited)
- H&M (limited)
- ShopStyle
- Lyst (unreliable - has strong anti-scraping)

**Note:** Success depends on retailer's anti-scraping measures. Many will fail.

---

## Recommended Workflow

### For Development
```bash
# Fast, instant, no issues
python _simple_seed_1000.py
```

### For Production / Real Data
```bash
# 1. Gather product data from your sources
#    (spreadsheet, API, export, manual collection)

# 2. Format as CSV with proper columns

# 3. Import to database
python manage.py seed_products_1000 --csv your_products.csv

# 4. Verify via API
python manage.py runserver
# Visit: http://127.0.0.1:8000/api/products/
```

### For Hybrid Approach
```bash
# Start with synthetic data for development
python _simple_seed_1000.py

# Later, replace with real data
python manage.py seed_products_1000 --csv products.csv
```

---

## Real Data Sources

If you want to collect real product data:

### 1. **Public APIs**
- Nike API (limited public access)
- Adidas official API (may require approval)
- Shopify stores (publicly accessible product data)

### 2. **Fashion Data Providers**
- Keepa (Amazon price tracking)
- DataWeave (fashion data)
- Semrush (product data)

### 3. **Manual Collection**
- Browser plugins to extract product data
- Affiliate feeds from retailers
- Fashion retailer catalogs

### 4. **Open Data**
- GitHub fashion datasets
- Public fashion databases
- Kaggle fashion datasets

---

## Verification

After seeding, verify your data:

```bash
# View via API
python manage.py runserver
# Open: http://127.0.0.1:8000/api/products/

# Check database directly
python manage.py shell
>>> from api_app.models import Product
>>> Product.objects.count()  # Total products
>>> Product.objects.exclude(brand='Unknown').count()  # With brands
>>> Product.objects.filter(size__isnull=False).count()  # With sizes
```

---

## CSV Import Troubleshooting

**Error: "Invalid price format"**
- Ensure price column contains only numbers (89.99, not $89.99)

**Error: "Row missing required fields"**
- Check that name, brand, price, retailer, product_url are not empty

**Error: "CSV file not found"**
- Ensure CSV file path is correct and file exists

**Sizes not appearing**
- Use pipe separator `|` (not comma) for size fields
- Example: `XS|S|M|L|XL` (not `XS, S, M, L, XL`)

---

## Quick Start Examples

### Example 1: Load synthetic data (1 minute)
```bash
cd backend
python _simple_seed_1000.py
```

### Example 2: Load 10 real Nike products
```bash
# Create nike_products.csv with Nike data
# Then:
python manage.py seed_products_1000 --csv nike_products.csv
```

### Example 3: Mix synthetic + real data
```bash
# First seed synthetic
python _simple_seed_1000.py

# Then add real products
python manage.py seed_products_1000 --csv real_products.csv
```

---

## Key Takeaways

| Method | Speed | Real Data | Reliability | Best For |
|--------|-------|-----------|-------------|----------|
| Synthetic | ⚡ Instant | ❌ No | ✅✅✅ Perfect | Development |
| CSV Import | 🚀 Fast | ✅ Yes | ✅✅✅ Perfect | Production |
| Web Scraping | 🐢 Slow | ✅ Yes | ⚠️ Unreliable | Edge cases |

---

## Questions?

Check:
1. `SCRAPING_GUIDE.md` - Technical scraping details
2. `sample_products.csv` - CSV format example
3. `_simple_seed_1000.py` - Synthetic data generator
4. `manage.py seed_products_1000 --help` - CSV import help
