## Database Setup

1. Create the database in pgAdmin: `CREATE DATABASE fashion_search;`
2. Run `migrations/001_create_images_table.sql` in the pgAdmin Query Tool
3. Download `images.csv` from the shared location and place it anywhere on your machine
4. Open pgAdmin PSQL Tool (Tools → PSQL Tool) and run:

   \COPY images FROM 'your/local/path/images.csv' WITH (FORMAT csv, HEADER true);

Notes:
- After loading the CSV, run the index creation statements in `migrations/001_create_images_table.sql` for faster queries.
- Verify the load with queries such as `SELECT COUNT(*) FROM images;` (expected ~5403 rows).

Do not commit the dataset to the repo. Ensure `images.csv` is ignored in `.gitignore`.
