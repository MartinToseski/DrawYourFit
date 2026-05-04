"""
Django management command to seed 1000 t-shirts and normal clothing products from Lyst
Filters out inappropriate content (lingerie, swimwear, lounge wear)
"""

import re
import json
import requests
from django.core.management.base import BaseCommand
from api_app.models import Product


class Command(BaseCommand):
    help = 'Seed 1000 t-shirts and normal clothing products from Lyst with filtering'

    LYST_SEEDS = [
        "https://www.lyst.com/shop/mens-clothing/",
        "https://www.lyst.com/shop/womens-clothing/",
        "https://www.lyst.com/shop/mens-shirts/",
        "https://www.lyst.com/shop/womens-shirts/",
        "https://www.lyst.com/shop/womens-dresses/",
        "https://www.lyst.com/shop/mens-jackets/",
        "https://www.lyst.com/shop/womens-jackets/",
    ]

    EXCLUDE_KEYWORDS = {
        'lingerie', 'bikini', 'swimwear', 'swimsuit', 'bathing suit', 'beach',
        'lounge', 'sleepwear', 'nightgown', 'intimates', 'underwear',
        'corset', 'bra', 'panties', 'thong', 'g-string', 'halter', 'mesh'
    }

    def is_inappropriate(self, text):
        """Check if product name contains inappropriate keywords"""
        if not text:
            return False
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.EXCLUDE_KEYWORDS)

    def infer_gender(self, seed_url):
        """Infer gender from seed URL"""
        u = seed_url.lower()
        if "mens" in u or "men" in u:
            return "male"
        if "womens" in u or "women" in u or "dress" in u:
            return "female"
        return "unisex"

    def infer_garment_type(self, product_url):
        """Infer garment type from product URL"""
        u = product_url.lower()
        if "dress" in u:
            return "dress"
        if "shirt" in u or "tops" in u or "blouse" in u or "t-shirt" in u:
            return "shirt"
        if "jacket" in u or "coat" in u or "blazer" in u:
            return "jacket"
        if "pants" in u or "trouser" in u or "jean" in u:
            return "pants"
        if "sweater" in u or "hoodie" in u:
            return "sweater"
        if "shoe" in u or "sneaker" in u or "boot" in u:
            return "shoe"
        if "bag" in u or "accessor" in u:
            return "accessory"
        return "other"

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("=" * 70))
        self.stdout.write(self.style.SUCCESS("Scraping t-shirts and normal clothing from Lyst"))
        self.stdout.write(self.style.SUCCESS("Target: 1000 products (excluding lingerie, swimwear, etc)"))
        self.stdout.write(self.style.SUCCESS("=" * 70))
        self.stdout.write("")

        created = 0
        target = 1000
        headers = {"User-Agent": "Mozilla/5.0"}
        seen_urls = set(Product.objects.values_list("product_url", flat=True))

        for seed_url in self.LYST_SEEDS:
            if created >= target:
                break

            self.stdout.write(f"\nScraping: {seed_url}")

            for page in range(1, 50):
                if created >= target:
                    break

                page_url = f"{seed_url}?page={page}"
                try:
                    resp = requests.get(page_url, headers=headers, timeout=15)
                    if resp.status_code != 200:
                        continue
                except Exception as e:
                    self.stdout.write(f"  Error fetching page {page}: {e}")
                    continue

                # Extract JSON-LD scripts
                scripts = re.findall(
                    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
                    resp.text,
                    re.S | re.I,
                )

                products_on_page = 0
                for raw in scripts:
                    if created >= target:
                        break

                    text = raw.strip()
                    if not text:
                        continue

                    try:
                        data = json.loads(text)
                    except Exception:
                        continue

                    # Handle ItemList format
                    if isinstance(data, dict) and data.get("@type") == "ItemList":
                        elements = data.get("itemListElement", [])
                        for entry in elements:
                            if created >= target:
                                break

                            item = entry.get("item", {}) if isinstance(entry, dict) else {}
                            if not isinstance(item, dict):
                                continue

                            product_url = item.get("url")
                            name = item.get("name") or "Unknown"

                            # FILTER: Skip inappropriate products
                            if self.is_inappropriate(name):
                                self.stdout.write(f"    ⊘ Skipped: {name[:60]}")
                                continue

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

                            # Create product
                            try:
                                Product.objects.create(
                                    brand=str(brand)[:200],
                                    product_name=str(name)[:400],
                                    garment_type=self.infer_garment_type(product_url),
                                    gender=self.infer_gender(seed_url),
                                    material="Unknown",
                                    price_amount=price_val,
                                    price_currency=str(currency)[:10],
                                    retailer=str(retailer)[:200],
                                    product_url=product_url,
                                    image_url=str(image_url),
                                )
                                seen_urls.add(product_url)
                                created += 1
                                products_on_page += 1
                                self.stdout.write(f"    ✓ {name[:60]}")
                            except Exception as e:
                                self.stdout.write(f"    ! Error creating product: {e}")
                                continue

                if products_on_page == 0:
                    self.stdout.write(f"  Page {page}: No products found, stopping pagination")
                    break

        total = Product.objects.count()
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=" * 70))
        self.stdout.write(self.style.SUCCESS(f"✓ Created {created} new products from real Lyst URLs"))
        self.stdout.write(self.style.SUCCESS(f"✓ Total products in DB: {total}"))
        self.stdout.write(self.style.SUCCESS("=" * 70))
