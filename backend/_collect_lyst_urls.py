import re
import requests
from urllib.parse import urljoin

BASE = "https://www.lyst.com"
SEEDS = [
    "https://www.lyst.com/shop/clothing/",
    "https://www.lyst.com/shop/womens-clothing/",
    "https://www.lyst.com/shop/mens-clothing/",
    "https://www.lyst.com/shop/womens-dresses/",
    "https://www.lyst.com/shop/womens-jackets/",
    "https://www.lyst.com/shop/womens-tops/",
    "https://www.lyst.com/shop/mens-shirts/",
    "https://www.lyst.com/shop/mens-jackets/",
]

headers = {"User-Agent": "Mozilla/5.0"}
product_urls = []
seen = set()

# Lyst product URLs typically contain /clothing/ and product slug details.
product_pattern = re.compile(r"^https://www\.lyst\.com/.+/(clothing|shoes|bags|accessories)/.+/?$", re.I)

for seed in SEEDS:
    try:
        r = requests.get(seed, headers=headers, timeout=25)
        if r.status_code != 200:
            print(f"seed_failed {seed} {r.status_code}")
            continue
        for href in re.findall(r'href=["\']([^"\']+)["\']', r.text, re.I):
            href = href.strip()
            if not href:
                continue
            full = urljoin(BASE, href)
            full = full.split("?")[0].split("#")[0]
            if not full.startswith("https://www.lyst.com/"):
                continue
            if full in seen:
                continue
            if product_pattern.match(full):
                seen.add(full)
                product_urls.append(full)
    except Exception as ex:
        print(f"seed_error {seed} {ex}")

# Fallback: accept /shop/ links that look like PDP URLs
if len(product_urls) < 100:
    for seed in SEEDS:
        try:
            r = requests.get(seed, headers=headers, timeout=25)
            if r.status_code != 200:
                continue
            for href in re.findall(r'href=["\']([^"\']+)["\']', r.text, re.I):
                href = href.strip()
                full = urljoin(BASE, href).split("?")[0].split("#")[0]
                if full in seen:
                    continue
                if full.startswith("https://www.lyst.com/shop/") and len(full.rstrip('/').split('/')) >= 6:
                    seen.add(full)
                    product_urls.append(full)
        except Exception:
            continue

print(f"collected={len(product_urls)}")
for u in product_urls[:130]:
    print(u)
