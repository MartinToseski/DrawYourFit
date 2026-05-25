import os
import faiss
import numpy as np
import psycopg2
from psycopg2.extras import RealDictCursor
from api_app.services.fashion_clip_service import FashionCLIPService
from PIL import Image

INDEX_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fashion_index.faiss")


class FashionIndexer:
    def __init__(self):
        self.index = None
        self.clip_service = FashionCLIPService()
        self.db_params = {
            "dbname": os.getenv("DB_NAME", "fashion_search"),
            "user": os.getenv("DB_USER", "postgres"),
            "password": os.getenv("DB_PASSWORD", "aykhan"),
            "host": os.getenv("DB_HOST", "localhost"),
            "port": os.getenv("DB_PORT", "5432"),
        }

    def build_index(self, image_folder):
        embeddings = []

        conn = psycopg2.connect(**self.db_params)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("ALTER TABLE images ADD COLUMN IF NOT EXISTS faiss_index INTEGER;")
            cursor.execute("UPDATE images SET faiss_index = NULL;")

            cursor.execute("SELECT image, label FROM images;")
            rows = cursor.fetchall()
            print(f"Encoding {len(rows)} items from the 'images' table...")

            faiss_row_counter = 0

            for row in rows:
                image_uuid = str(row["image"])
                label = row["label"] or "unknown"

                try:
                    filename = f"{image_uuid}.jpg"
                    img_path = os.path.join(image_folder, filename)

                    if not os.path.exists(img_path):
                        if os.path.exists(os.path.join(image_folder, f"{image_uuid}.png")):
                            img_path = os.path.join(image_folder, f"{image_uuid}.png")
                        else:
                            print(f"Warning: Image file not found for UUID {image_uuid}. Skipping.")
                            continue

                    image = Image.open(img_path).convert("RGB")
                    vector = self.clip_service.get_embedding(image)

                    if any(v != 0 for v in vector):
                        embeddings.append(np.array(vector).astype("float32"))

                        cursor.execute(
                            "UPDATE images SET faiss_index = %s WHERE image = %s;",
                            (faiss_row_counter, image_uuid),
                        )

                        print(f"Indexed row {faiss_row_counter}: {label} ({image_uuid[:8]}...)")
                        faiss_row_counter += 1
                    else:
                        print(f"Skipping {image_uuid}: Model returned zero vector.")

                except Exception as e:
                    print(f"Skipping product {image_uuid} due to error: {e}")
            conn.commit()

        except Exception as db_err:
            conn.rollback()
            print(f"Database transaction failed: {db_err}")
            return
        finally:
            cursor.close()
            conn.close()

        if not embeddings:
            print("Error: No embeddings were generated. Index not built.")
            return

        embeddings_np = np.stack(embeddings)
        dimension = embeddings_np.shape[1]

        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings_np)

        faiss.write_index(self.index, INDEX_FILE)
        print(f"Success. FAISS index saved to {INDEX_FILE}. Index pointers saved to PostgreSQL.")

    def load_index(self):
        if os.path.exists(INDEX_FILE):
            self.index = faiss.read_index(INDEX_FILE)
            return True
        return False

    def sync_faiss_indices(self, image_folder: str) -> int:
        return sync_faiss_indices_only(image_folder, self.db_params)


def sync_faiss_indices_only(image_folder: str, db_params: dict | None = None) -> int:
    """
    Write images.faiss_index to match fashion_index.faiss using build_index() ordering.
    Does not load FashionCLIP.
    """
    if not os.path.exists(INDEX_FILE):
        raise FileNotFoundError(f"FAISS index file not found: {INDEX_FILE}")

    params = db_params or {
        "dbname": os.getenv("DB_NAME", "fashion_search"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "aykhan"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
    }

    expected = faiss.read_index(INDEX_FILE).ntotal
    folder = os.path.abspath(image_folder)

    disk_ids: set[str] = set()
    for name in os.listdir(folder):
        if name.endswith((".jpg", ".jpeg", ".png")):
            disk_ids.add(name.rsplit(".", 1)[0])

    conn = psycopg2.connect(**params)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cursor.execute("ALTER TABLE images ADD COLUMN IF NOT EXISTS faiss_index INTEGER;")
        cursor.execute("UPDATE images SET faiss_index = NULL;")
        cursor.execute("SELECT image FROM images;")
        rows = cursor.fetchall()

        assigned = 0
        for row in rows:
            image_uuid = str(row["image"])
            if image_uuid not in disk_ids:
                continue

            cursor.execute(
                "UPDATE images SET faiss_index = %s WHERE image = %s;",
                (assigned, image_uuid),
            )
            assigned += 1
            if assigned >= expected:
                break

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    if assigned != expected:
        raise RuntimeError(
            f"Synced {assigned} image rows but fashion_index.faiss contains "
            f"{expected} vectors. Rebuild with: poetry run python build_indexes.py"
        )

    try:
        from api_app.images_repository import clear_faiss_row_cache

        clear_faiss_row_cache()
    except Exception:
        pass

    return assigned
