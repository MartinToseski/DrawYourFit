import re
import requests

urls = [
    "https://www.lyst.com/shop/clothing/",
    "https://www.shopstyle.com/browse/womens-clothes",
    "https://www2.hm.com/en_us/women/products/dresses.html",
    "https://www.zara.com/us/en/woman-dresses-l1066.html",
]

for u in urls:
    try:
        r = requests.get(u, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        hint = bool(re.search(r"product|pdp|/shop/", r.text, re.I))
        print(f"URL {u}")
        print(f"status={r.status_code} len={len(r.text)} hint={hint}")
    except Exception as e:
        print(f"ERR {u} {e}")
