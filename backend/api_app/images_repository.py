import os
from functools import lru_cache
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor

_IMAGE_COLUMNS = "image, sender_id, label, kids, faiss_index"
_BACKEND_DIR = Path(__file__).resolve().parent.parent
FAISS_INDEX_FILE = _BACKEND_DIR / "fashion_index.faiss"


def _db_params():
    return {
        "dbname": os.getenv("DB_NAME", "fashion_search"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "aykhan"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
    }


def _resolve_images_folder() -> Path:
    candidates = [
        Path(os.getenv("IMAGES_MEDIA_ROOT", "")),
        _BACKEND_DIR.parent / "images_compressed",
        _BACKEND_DIR / "images_compressed",
    ]
    for candidate in candidates:
        if candidate and candidate.exists() and candidate.is_dir():
            return candidate
    return _BACKEND_DIR.parent / "images_compressed"


@lru_cache(maxsize=1)
def _disk_image_ids() -> frozenset[str]:
    folder = _resolve_images_folder()
    if not folder.exists():
        return frozenset()

    ids: set[str] = set()
    for name in os.listdir(folder):
        if name.endswith((".jpg", ".jpeg", ".png")):
            ids.add(name.rsplit(".", 1)[0])
    return frozenset(ids)


def _faiss_ntotal() -> int | None:
    if not FAISS_INDEX_FILE.exists():
        return None
    import faiss

    return int(faiss.read_index(str(FAISS_INDEX_FILE)).ntotal)


@lru_cache(maxsize=1)
def _faiss_row_map_from_db() -> dict[int, dict]:
    with psycopg2.connect(**_db_params()) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                f"""
                SELECT {_IMAGE_COLUMNS}
                FROM images
                WHERE faiss_index IS NOT NULL
                ORDER BY faiss_index;
                """
            )
            rows = cursor.fetchall()

    return {
        int(row["faiss_index"]): row
        for row in rows
        if row.get("faiss_index") is not None
    }


def _faiss_row_map_positional() -> dict[int, dict]:
    """Mirror build_index() ordering: table scan + on-disk image file."""
    ntotal = _faiss_ntotal()
    if not ntotal:
        return {}

    disk_ids = _disk_image_ids()
    row_map: dict[int, dict] = {}

    with psycopg2.connect(**_db_params()) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(f"SELECT {_IMAGE_COLUMNS} FROM images;")
            faiss_idx = 0
            for row in cursor.fetchall():
                if str(row["image"]) not in disk_ids:
                    continue
                row_map[faiss_idx] = row
                faiss_idx += 1
                if faiss_idx >= ntotal:
                    break

    return row_map


def get_faiss_row_map() -> dict[int, dict]:
    db_map = _faiss_row_map_from_db()
    if db_map:
        return db_map
    return _faiss_row_map_positional()


def count_images_with_faiss_index() -> int:
    return len(_faiss_row_map_from_db())


def clear_faiss_row_cache() -> None:
    _disk_image_ids.cache_clear()
    _faiss_row_map_from_db.cache_clear()


def fetch_images_ranked(limit: int) -> list[dict]:
    row_map = get_faiss_row_map()
    if row_map:
        return [row_map[idx] for idx in sorted(row_map.keys())[:limit]]

    with psycopg2.connect(**_db_params()) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                f"""
                SELECT {_IMAGE_COLUMNS}
                FROM images
                ORDER BY label
                LIMIT %s;
                """,
                (limit,),
            )
            return list(cursor.fetchall())


def fetch_images_by_faiss_indices(faiss_indices: list[int]) -> dict[int, dict]:
    if not faiss_indices:
        return {}

    row_map = get_faiss_row_map()
    return {idx: row_map[idx] for idx in faiss_indices if idx in row_map}
