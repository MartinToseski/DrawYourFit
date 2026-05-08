import json
import re
import requests

from api_app.models import Product

TARGET = 100
HEADERS = {"User-Agent": "Mozilla/5.0"}

SEEDS = [
    "https://www.lyst.com/shop/clothing/",
    "https://www.lyst.com/shop/womens-clothing/",
    "https://www.lyst.com/shop/mens-clothing/",
    "https://www.lyst.com/shop/dresses/",
    "https://www.lyst.com/shop/mens-shirts/",
    "https://www.lyst.com/shop/mens-jackets/",
]


def infer_gender(url: str) -> str:
    u = url.lower()
    if "mens" in u or "men" in u:
        return "male"
    if "womens" in u or "women" in u or "dress" in u:
        return "female"
    return "unisex"


def infer_garment_type(url: str) -> str:
    u = url.lower()
    if "dress" in u:
        return "dress"
    if "shirt" in u or "tops" in u or "blouse" in u:
        return "shirt"
    if "jacket" in u or "coat" in u or "blazer" in u:
        return "jacket"
    if "pants" in u or "trouser" in u or "jean" in u:
        return "pants"
    if "shoe" in u or "sneaker" in u or "boot" in u:
        return "shoe"
    if "bag" in u or "accessor" in u:
        return "accessory"
    return "other"


created = 0
seen_urls = set(Product.objects.values_list("product_url", flat=True))

for seed in SEEDS:
    if created >= TARGET:
        break

    for page in range(1, 9):
        if created >= TARGET:
            break

        page_url = f"{seed}?page={page}"
        try:
            resp = requests.get(page_url, headers=HEADERS, timeout=25)
            if resp.status_code != 200:
                continue
        except Exception:
            continue

        scripts = re.findall(
            r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
            resp.text,
            re.S | re.I,
        )

        for raw in scripts:
            if created >= TARGET:
                break

            text = raw.strip()
            if not text:
                continue

            try:
                data = json.loads(text)
            except Exception:
                continue

            if isinstance(data, dict) and data.get("@type") == "ItemList":
                elements = data.get("itemListElement", [])
                for entry in elements:
                    if created >= TARGET:
                        break

                    item = entry.get("item", {}) if isinstance(entry, dict) else {}
                    if not isinstance(item, dict):
                        continue

                    product_url = item.get("url")
                    name = item.get("name") or "Unknown"
                    image = item.get("image")
                    brand = "Unknown"
                    brand_obj = item.get("brand")
                    if isinstance(brand_obj, dict):
                        brand = brand_obj.get("name") or brand
                    elif isinstance(brand_obj, str):
                        brand = brand_obj

                    offers = item.get("offers") if isinstance(item.get("offers"), dict) else {}
                    price = offers.get("price") or offers.get("lowPrice") or 0
                    currency = offers.get("priceCurrency") or "USD"
                    seller = offers.get("seller") if isinstance(offers.get("seller"), dict) else {}
                    retailer = seller.get("name") or "Lyst"

                    if not product_url or not str(product_url).startswith("https://www.lyst.com/"):
                        continue
                    if product_url in seen_urls:
                        continue

                    try:
                        price_val = float(price)
                    except Exception:
                        price_val = 0.0

                    if isinstance(image, list):
                        image_url = image[0] if image else "https://www.lyst.com/"
                    else:
                        image_url = image or "https://www.lyst.com/"

                    Product.objects.create(
                        brand=str(brand)[:200],
                        product_name=str(name)[:400],
                        garment_type=infer_garment_type(product_url),
                        garment_subtype=None,
                        gender=infer_gender(seed),
                        material="Unknown",
                        price_amount=price_val,
                        price_currency=str(currency)[:10],
                        sale_amount=None,
                        retailer=str(retailer)[:200],
                        product_url=product_url,
                        image_url=str(image_url),
                    )
                    seen_urls.add(product_url)
                    created += 1

print(f"Created {created} new products from real Lyst URLs.")
print(f"Total products in DB: {Product.objects.count()}")
