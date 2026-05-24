import re, json, requests
u = "https://www.lyst.com/shop/clothing/"
r = requests.get(u, timeout=25, headers={"User-Agent":"Mozilla/5.0"})
print("status", r.status_code, "len", len(r.text))
print("jsonld", len(re.findall(r'application/ld\+json', r.text)))
print("nextdata", "__NEXT_DATA__" in r.text)
for pat in ["product", "products", "price", "image", "brand", "retailer", "data-testid"]:
    print(pat, bool(re.search(pat, r.text, re.I)))
scripts = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', r.text, re.S|re.I)
print("scripts", len(scripts))
for i,s in enumerate(scripts[:3],1):
    print("script",i,"snippet",s[:250].replace('\n',' '))
