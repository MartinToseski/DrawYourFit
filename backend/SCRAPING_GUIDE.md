# Scraping Guide

This project now uses a database-backed scraping flow.

## What scraping does

The scraper takes retailer product URLs, extracts product data, validates the result, and saves the product into the Django database.

Supported retailers are defined by the scraper factory in the backend. Common examples are `Lyst`, `ShopStyle`, `ZARA`, and `H&M`.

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