# Scraping Guide

This project uses a database-backed scraping flow with multiple options for getting real product data.

## What scraping does

The scraper takes retailer product URLs, extracts product data, validates the result, and saves the product into the Django database.

Supported retailers are defined by the scraper factory in the backend. Common examples are `Lyst`, `ShopStyle`, `ZARA`, and `H&M`.

## Options for getting product data

### Option 1: Realistic Synthetic Data (Recommended for development)

Generate 1000 realistic fashion products instantly with proper data structure:

```bash
python _simple_seed_1000.py
```

This creates diverse products with:
- ✅ Real brand names (Nike, Adidas, ZARA, Gucci, etc.)
- ✅ All sizes properly defined
- ✅ Valid prices and currency
- ✅ Complete product information

Perfect for **development, testing, and UI mockups**.

### Option 2: Import Real Data from CSV (Recommended for real data)

Create a CSV file with your product data:

```bash
python manage.py seed_products_1000 --csv products.csv
```

**CSV Format:**
```
name,brand,price,currency,retailer,product_url,image_url,garment_type,gender,material,sizes
Nike Air Force 1,Nike,89.99,USD,Nike.com,https://nike.com/air-force-1,https://image.jpg,shoe,unisex,Leather,6|7|8|9|10|11|12|13
ZARA T-Shirt,ZARA,25.99,USD,ZARA,https://zara.com/tshirt,https://image.jpg,shirt,male,Cotton,XS|S|M|L|XL|XXL
```

**CSV Field Notes:**
- `sizes`: Use pipe separator `|` or comma (e.g., `XS|S|M|L|XL`)
- `price`: Numeric value (no currency symbol)
- `currency`: ISO code (USD, EUR, GBP)
- `garment_type`: shirt|pants|dress|jacket|sweater|shoe|accessory|other
- `gender`: male|female|unisex

A sample CSV is available at: `sample_products.csv`

### Option 3: Scrape Specific Retailer URLs

For manual scraping of specific products:

```bash
python manage.py scrape_products --retailer ASOS --urls url1 url2 url3
python manage.py scrape_products --retailer HM --file urls.txt
```

**Note:** Some retailers (like Lyst, ASOS) have strong anti-scraping measures. This may fail.

## How to scrape data

Run the Django management command from the `backend` folder:

```bash
python manage.py scrape_products --retailer Lyst --url https://www.lyst.com/products/...
```

Useful options:

```bash
python manage.py scrape_products --retailer Lyst --urls url1 url2 url3
python manage.py scrape_products --retailer Lyst --file urls.txt
python manage.py scrape_products --retailer Lyst --url https://www.lyst.com/products/... --dry-run
python manage.py scrape_products --retailer Lyst --url https://www.lyst.com/products/... --verbose
```

### Option summary

- `--retailer`: required retailer name.
- `--url`: scrape one product URL.
- `--urls`: scrape multiple product URLs from the command line.
- `--file`: scrape URLs listed one per line in a text file.
- `--csv`: import from CSV file (seed_products_1000 command only).
- `--dry-run`: scrape and validate without saving to the database.
- `--verbose`: enable extra logging.

## How to view scraped data

After scraping, view the saved products through the API:

```bash
python manage.py runserver
```

Then open:

```text
http://127.0.0.1:8000/api/products/
```

That endpoint returns the latest saved products, including:

- product name and brand
- garment type and subtype
- gender
- pricing
- retailer
- product and image URLs
- sizes and colours

## Expected flow

1. Pick retailer product URLs.
2. Run `scrape_products`.
3. Confirm products were saved.
4. View them with `/api/products/`.

## Notes

- The old file-based `scrape` command and `scraped-results` endpoint are no longer part of the current flow.
- If a URL is invalid or the scraper cannot parse the page, the command reports it as failed.
- The `--dry-run` mode is useful when you want to verify parsing without writing anything to the database.