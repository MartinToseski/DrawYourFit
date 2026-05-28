from pathlib import Path
from django.core.files.uploadedfile import SimpleUploadedFile

BASE_DIR = Path(__file__).parent

SKETCH_DIR = BASE_DIR / "sketches"
FAILURE_DIR = SKETCH_DIR / "failure"

SUBTYPE_MAPPING = {
    # TSHIRT
    "crew-neck-tshirt": "T-Shirt",
    "v-neck-tshirt": "T-Shirt",
    "tshirt": "T-Shirt",

    # SHIRT
    "polo-shirt": "Shirt",
    "shirt": "Shirt",

    # LONG SLEEVE
    "crew-neck-long-sleeve": "Long Sleeve",
    "v-neck-long-sleeve": "Long Sleeve",
    "zip-jacket": "Long Sleeve",
    "jacket": "Long Sleeve",
    "long-sleeve": "Long Sleeve",

    # SWEATER
    "crew-neck-sweater": "Sweater",
    "sweater": "Sweater",

    # PANTS
    "straight-leg-pants": "Pants",
    "wide-leg-pants": "Pants",
    "tapered-pants": "Pants",
    "pants": "Pants",

    # DRESS
    "short-sleeve-dress": "Dress",
    "ruffle-dress": "Dress",
    "halter-maxi-dress": "Dress",
    "dress": "Dress",
}


def load_sketch(filename: str):
    path = SKETCH_DIR / filename
    with open(path, "rb") as file:
        return SimpleUploadedFile(
            filename,
            file.read(),
            content_type="image/png",
        )


def load_failure_sketch(filename: str):
    path = FAILURE_DIR / filename
    with open(path, "rb") as file:
        return SimpleUploadedFile(
            filename,
            file.read(),
            content_type="image/png",
        )


def get_sketches():
    return sorted(
        file.name
        for file in SKETCH_DIR.glob("*.png")
    )


def infer_clothing_type(filename: str):
    lower = filename.lower()
    for subtype, category in SUBTYPE_MAPPING.items():
        if subtype in lower:
            return category

    raise ValueError(f"Cannot infer clothing type from filename: {filename}")