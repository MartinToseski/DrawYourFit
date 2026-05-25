"""Fast sync of images.faiss_index to match fashion_index.faiss (no ML models)."""
import os
import sys
import time
from pathlib import Path

import faiss
import psycopg2
from psycopg2.extras import RealDictCursor, execute_batch

BACKEND_DIR = Path(__file__).resolve().parent
INDEX_FILE = BACKEND_DIR / "fashion_index.faiss"
IMAGE_FOLDER = BACKEND_DIR.parent / "images_compressed"


def log(msg: str) -> None:
    print(msg, flush=True)


def main() -> int:
    t0 = time.perf_counter()

    if not INDEX_FILE.is_file():
        log(f"Missing FAISS index: {INDEX_FILE}")
        return 1

    if not IMAGE_FOLDER.is_dir():
        log(f"Missing image folder: {IMAGE_FOLDER}")
        return 1

    expected = int(faiss.read_index(str(INDEX_FILE)).ntotal)
    log(f"[{time.perf_counter() - t0:.1f}s] FAISS vectors: {expected}")

    log(f"[{time.perf_counter() - t0:.1f}s] Scanning {IMAGE_FOLDER} ...")
    log("  (slow on OneDrive — listing ~5k+ files can take 1–5+ minutes)")
    disk_ids: set[str] = set()
    scanned = 0
    with os.scandir(IMAGE_FOLDER) as entries:
        for entry in entries:
            scanned += 1
            if scanned % 1000 == 0:
                log(f"  ... {scanned} entries scanned")
            if not entry.is_file():
                continue
            name = entry.name
            if name.endswith((".jpg", ".jpeg", ".png")):
                disk_ids.add(name.rsplit(".", 1)[0])
    log(f"[{time.perf_counter() - t0:.1f}s] Image files on disk: {len(disk_ids)}")

    db_params = {
        "dbname": os.getenv("DB_NAME", "fashion_search"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "aykhan"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
    }

    conn = psycopg2.connect(**db_params)
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("ALTER TABLE images ADD COLUMN IF NOT EXISTS faiss_index INTEGER;")
        cur.execute("UPDATE images SET faiss_index = NULL;")
        cur.execute("SELECT image FROM images;")
        rows = cur.fetchall()
        log(f"[{time.perf_counter() - t0:.1f}s] DB rows: {len(rows)}")

        updates: list[tuple[int, str]] = []
        for row in rows:
            image_uuid = str(row["image"])
            if image_uuid not in disk_ids:
                continue
            updates.append((len(updates), image_uuid))
            if len(updates) >= expected:
                break

        if len(updates) != expected:
            log(
                f"ERROR: matched {len(updates)} rows with files, expected {expected}. "
                "Rebuild index: poetry run python build_indexes.py"
            )
            return 1

        execute_batch(
            cur,
            "UPDATE images SET faiss_index = %s WHERE image = %s::uuid;",
            updates,
            page_size=200,
        )
        conn.commit()
        log(f"[{time.perf_counter() - t0:.1f}s] Updated faiss_index for {len(updates)} rows.")

        cur.execute("SELECT COUNT(*) AS n FROM images WHERE faiss_index IS NOT NULL;")
        count = cur.fetchone()["n"]
        cur.execute(
            "SELECT MIN(faiss_index) AS min, MAX(faiss_index) AS max "
            "FROM images WHERE faiss_index IS NOT NULL;"
        )
        bounds = cur.fetchone()
        log(f"Verify: {count} rows, range {bounds['min']}..{bounds['max']}")
        log(f"Done in {time.perf_counter() - t0:.1f}s total.")
        return 0
    except Exception as exc:
        conn.rollback()
        log(f"FAILED: {exc}")
        return 1
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
