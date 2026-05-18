# Scraping Guide

This project uses a single real-data flow: scrape a supported retailer or import a CSV, then save the result to the Django database.

## 1) Real product data

Use the Django management command for supported retailer product pages that expose usable HTML, JSON-LD, or a public endpoint:

```bash
python manage.py scrape_products --retailer ShopStyle --url https://www.shopstyle.com/browse/product/...
python manage.py scrape_products --retailer ShopStyle --urls url1 url2 url3
python manage.py scrape_products --retailer ShopStyle --file urls.txt
python manage.py scrape_products --retailer ShopStyle --url https://www.shopstyle.com/browse/product/... --dry-run
```

Supported examples include `ShopStyle`, `ZARA`, and `H&M`.

`urls.txt` should contain one real product URL per line. Blank lines and lines starting with `#` are ignored.

Example:

```text
# one product URL per line
https://www.shopstyle.com/browse/product/...
https://www.zara.com/...
https://www2.hm.com/...
```

If you already have a real product export or feed, import it with CSV:

```bash
python manage.py seed_products_1000 --csv products.csv
```

CSV columns:

```text
name,brand,price,currency,retailer,product_url,image_url,garment_type,gender,material,sizes
```

Notes:
- `sizes` can use `|` or commas.
- `price` must be numeric.
- `brand` and `sizes` are required by validation.

## 2) View the saved products

Run the backend and open the API:

```bash
python manage.py runserver
```

```text
http://127.0.0.1:8000/api/products/
```

## Data flow

1. Choose a supported retailer product URL, a URL file, or a CSV feed.
2. Validate the record.
3. Save `Product`, `Size`, and `Colour` rows.
4. View the result through `/api/products/`.

## Notes

- Some retailers will still block automated scraping.
- If a page fails, use CSV import instead.
- `--dry-run` is useful when you want to confirm parsing without saving anything.