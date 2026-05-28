import os
import psycopg2
from psycopg2.extras import RealDictCursor
from vector_search import FashionIndexer

def run_indexing():
    IMAGE_FOLDER = "images_compressed"

    if not os.path.exists(IMAGE_FOLDER):
        print(f"Error: The folder '{IMAGE_FOLDER}' does not exist!")
        return

    db_params = {
        "dbname": "fashion_search",
        "user": "postgres",
        "password": "drawyourfit",
        "host": "localhost",
        "port": "5432"
    }

    print("Connecting to PostgreSQL database...")
    try:
        conn = psycopg2.connect(**db_params)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT image, label FROM images;")
        database_rows = cursor.fetchall()

        print(f"Found {len(database_rows)} rows in the database.")

        if len(database_rows) == 0:
            print("Error: The 'images' table is empty. Did you run the \\COPY command?")
            return

    except Exception as e:
        print(f"Database connection error: {e}")
        return

    try:
        print("Starting indexing process...")
        indexer = FashionIndexer()

        indexer.db_params = db_params

        indexer.build_index(IMAGE_FOLDER)

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_indexing()