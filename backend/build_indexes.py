import argparse
import os
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor
from vector_search import FashionIndexer, sync_faiss_indices_only

INDEX_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fashion_index.faiss")


def _resolve_image_folder(image_folder_arg: str | None) -> Path:
    script_dir = Path(__file__).resolve().parent
    candidates = []

    if image_folder_arg:
        candidates.append(Path(image_folder_arg).expanduser())

    candidates.extend(
        [
            script_dir.parent / "images_compressed",
            script_dir / "images_compressed",
            Path.cwd() / "images_compressed",
        ]
    )

    for candidate in candidates:
        if candidate.exists() and candidate.is_dir():
            return candidate

    return candidates[0] if candidates else script_dir.parent / "images_compressed"

def run_indexing():
    parser = argparse.ArgumentParser(description="Build the FAISS index from compressed product images.")
    parser.add_argument(
        "--image-folder",
        default=None,
        help="Path to the folder that contains the compressed product images.",
    )
    parser.add_argument(
        "--sync-indices",
        action="store_true",
        help="Only write faiss_index to PostgreSQL (fast). Requires an existing fashion_index.faiss.",
    )
    args = parser.parse_args()

    IMAGE_FOLDER = _resolve_image_folder(args.image_folder)

    if not IMAGE_FOLDER.exists():
        print(
            "Error: The image folder does not exist. "
            f"Looked for: {IMAGE_FOLDER}"
        )
        return

    db_params = {
        "dbname": os.getenv("DB_NAME", "fashion_search"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "aykhan"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
    }

    if args.sync_indices:
        print("Use sync_faiss_index.py for fast DB sync (no FashionCLIP load).", flush=True)
        from sync_faiss_index import main as sync_main

        raise SystemExit(sync_main())

    print("Connecting to PostgreSQL database...", flush=True)
    try:
        conn = psycopg2.connect(**db_params)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT image, label FROM images;")
        database_rows = cursor.fetchall()

        print(f"Found {len(database_rows)} rows in the database.", flush=True)

        if len(database_rows) == 0:
            print("Error: The 'images' table is empty. Did you run the \\COPY command?")
            return

    except Exception as e:
        print(f"Database connection error: {e}")
        return

    try:
        print("Starting indexing process...", flush=True)
        indexer = FashionIndexer()
        indexer.db_params = db_params
        indexer.build_index(str(IMAGE_FOLDER))

        if os.path.exists(INDEX_FILE):
            print(f"FAISS index available at {INDEX_FILE}")

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_indexing()