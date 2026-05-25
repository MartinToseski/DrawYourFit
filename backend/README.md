In Powershell, run:
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

In IDE terminal run:
poetry install

To run the project in different terminals:
poetry run python manage.py runserver
poetry run python tests/test_connection.py

### Troubleshooting
- If you see: "No file/folder found for package backend" — run `poetry install --no-root`, or set `package-mode = false` in `pyproject.toml`, or add a `packages` entry so Poetry can install the project package.
- If Poetry complains about Python version, install/switch to the version required by `pyproject.toml` (the project requires Python >=3.13 in this repo).
- For missing dependencies during runtime re-run `poetry install --no-root`.
- Large binary builds (numpy/torch) may take time — prefer wheels or a machine with prebuilt binaries.

### Development
- Start the Django server with `poetry run python manage.py runserver`.
- Use `http://127.0.0.1:8000/api/products/` for the database-backed product list.