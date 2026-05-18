In Powershell, run:
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

In IDE terminal run:
poetry install

To test the model run these commands in different terminals
poetry run python manage.py runserver
poetry run python tests/test_connection.py

## Run Scraper — Quick Steps

- **Prerequisites:** Python matching the project requirement and Poetry. See `pyproject.toml` for the exact Python version constraint.
- **Clone & enter repo:**
```
git clone <repo-url>
cd main/backend
```
- **Install dependencies (recommended):**
```
# Use Poetry to install dependencies only (avoid packaging error):
poetry install --no-root

# Alternative: create a venv and pip-install dependencies
python -m venv .venv
# PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt  # if you maintain this file
```
- **Run the scraper:**
```
# Replace path/to/scraper.py with the actual script path
poetry run python path/to/scraper.py

# Or with venv active
python path/to/scraper.py
```
- **Environment variables / secrets:**
```
# PowerShell
$env:API_KEY="your_api_key"

# CMD
set API_KEY=your_api_key
```

### Troubleshooting
- If you see: "No file/folder found for package backend" — run `poetry install --no-root`, or set `package-mode = false` in `pyproject.toml`, or add a `packages` entry so Poetry can install the project package.
- If Poetry complains about Python version, install/switch to the version required by `pyproject.toml` (the project requires Python >=3.13 in this repo).
- For missing dependencies during runtime re-run `poetry install --no-root` (or `pip install -r requirements.txt` with a venv).
- Large binary builds (numpy/torch) may take time — prefer wheels or a machine with prebuilt binaries.

### Scheduling / CI
- For periodic runs: use cron (Linux/macOS) or Task Scheduler (Windows) to activate the venv and run the script.
- For CI (GitHub Actions): checkout repo, setup Python, run `poetry install --no-root`, then run the scraper command.

If you'd like, I can insert the exact scraper script path into this README — tell me where the scraper file is located.

### Run the project scraper (exact steps)

1. Install dependencies (recommended):

```bash
# In project folder main/backend
poetry install --no-root
```

2. Run the retailer scraper management command (Django):

```bash
# Using Poetry
poetry run python manage.py scrape_products --retailer ShopStyle --url https://www.shopstyle.com/browse/product/...

# Or scrape a list of product URLs from a file
poetry run python manage.py scrape_products --retailer ShopStyle --file product_urls.txt

# Or with an activated venv
python manage.py scrape_products --retailer ShopStyle --url https://www.shopstyle.com/browse/product/...
```

This command scrapes retailer product pages and stores the results in the database.

The URL file should contain one product URL per line. Blank lines and lines starting with `#` are ignored.

3. Start the Django server and view scraped products via the API:

```bash
poetry run python manage.py runserver
# Open in browser or via curl:
# http://127.0.0.1:8000/api/products/
```

If you want me to change the scraper to target a different site or store results in the database, tell me the target and storage preference.