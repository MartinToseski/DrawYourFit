# Backend: Run & Scrape Quick Guide

This file explains how to run the Django backend and import or scrape real product data. It's a compact, copy-paste friendly checklist your friend can follow after pulling the repository.

> Location: `main/backend`

## 1) Pull and checkout

```powershell
# From repository root
git pull origin <branch>
cd "main\backend"
```

## 2) Create & activate Python virtualenv

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies (if `requirements.txt` exists)
pip install -r requirements.txt

# If project uses pyproject/poetry/ editable install
# pip install -e .

# Playwright (only if using Playwright scrapers)
pip install playwright
playwright install chromium
```

## 3) Apply migrations and create a superuser

```powershell
python manage.py migrate
python manage.py createsuperuser
```

## 4) Import real data (CSV) or run a scraper

Recommended: Import an existing CSV with real products:

```powershell
python manage.py seed_products_1000 --csv real_scraped_products.csv
```

Or generate a CSV with one of the included scrapers and import the result:

```powershell
# Generates real_scraped_products.csv
python real_api_scraper.py
# or
python enhanced_real_scraper.py

# Then import
python manage.py seed_products_1000 --csv real_scraped_products.csv
```

> Notes:
- CSV format is described in `SCRAPING_GUIDE.md` (`sample_products.csv` included).
- Use `--dry-run` on scraping management commands to validate parsing without saving (where supported).

## 5) Run the dev server and view products

```powershell
python manage.py runserver
# Open:
http://127.0.0.1:8000/api/products/
```

## Quick checks

```powershell
# View CSV head
Get-Content real_scraped_products.csv -TotalCount 10

# Quick DB count
python -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings'); import django; django.setup(); from api_app.models import Product; print(Product.objects.count())"
```

## Troubleshooting

- If scrapers time out, try running them locally with a visible browser or increase timeouts.
- If a retailer blocks requests (403), try the CSV import route or use different retailers.
- If dependencies fail to install, check Python version (recommended 3.10+) and activate the venv before installing.

---

See `SCRAPING_GUIDE.md` for the full guide and CSV format details.