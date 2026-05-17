"""
Simple seed script to populate database with 1000 realistic fashion products
No web scraping - just creates sample products with all required fields
Usage: python _simple_seed_1000.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from api_app.models import Product, Size
import random

# Sample data
BRANDS = [
    'Nike', 'Adidas', 'Puma', 'Reebok', 'Under Armour',
    'ZARA', 'H&M', 'Uniqlo', 'Gap', 'Banana Republic',
    'Gucci', 'Louis Vuitton', 'Chanel', 'Prada', 'Versace',
    'Ralph Lauren', 'Tommy Hilfiger', 'Calvin Klein', 'Armani', 'Dolce & Gabbana',
    'Arc\'teryx', 'Patagonia', 'Columbia', 'The North Face', 'Salomon',
    'Levi\'s', 'Wrangler', 'Diesel', 'True Religion', 'Seven For All Mankind',
    'Lacoste', 'Polo Ralph Lauren', 'Fred Perry', 'Burberry', 'Coach',
    'Vans', 'Converse', 'Timberland', 'Dr. Martens', 'New Balance',
]

GARMENT_TYPES = ['shirt', 'pants', 'dress', 'jacket', 'sweater', 'shoe', 'accessory']
GENDERS = ['male', 'female', 'unisex']
COLORS = ['Black', 'White', 'Gray', 'Navy', 'Blue', 'Red', 'Green', 'Brown', 'Beige', 'Pink']
RETAILERS = ['ZARA', 'H&M', 'Nike.com', 'Adidas.com', 'Amazon Fashion', 'ASOS', 'Farfetch']

SHIRT_NAMES = [
    'Classic Cotton T-Shirt', 'Striped Polo Shirt', 'Oxford Button-Down',
    'V-Neck Sweater', 'Long-Sleeve Henley', 'Crewneck Sweatshirt'
]

PANTS_NAMES = [
    'Slim-Fit Chinos', 'Straight-Leg Jeans', 'Tailored Trousers',
    'Athletic Joggers', 'Cargo Pants', 'Denim Shorts'
]

DRESS_NAMES = [
    'Midi Dress', 'Cocktail Dress', 'Summer Dress',
    'Evening Gown', 'Casual Day Dress', 'Wrap Dress'
]

JACKET_NAMES = [
    'Denim Jacket', 'Wool Blazer', 'Leather Jacket',
    'Winter Parka', 'Windbreaker', 'Bomber Jacket'
]

SHOE_NAMES = [
    'Running Sneakers', 'Casual Loafers', 'Dress Shoes',
    'Winter Boots', 'Canvas Slip-Ons', 'Athletic Trainers'
]

SIZES_MAP = {
    'shirt': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
    'pants': ['28', '30', '32', '34', '36', '38'],
    'dress': ['XS', 'S', 'M', 'L', 'XL'],
    'jacket': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
    'sweater': ['S', 'M', 'L', 'XL', 'XXL'],
    'shoe': ['6', '7', '8', '9', '10', '11', '12', '13'],
    'accessory': ['One Size'],
}

def get_product_names(garment_type):
    """Get appropriate product names for garment type"""
    mapping = {
        'shirt': SHIRT_NAMES,
        'pants': PANTS_NAMES,
        'dress': DRESS_NAMES,
        'jacket': JACKET_NAMES,
        'shoe': SHOE_NAMES,
    }
    return mapping.get(garment_type, [f'{garment_type.title()} Item'])

def generate_product_name(garment_type, brand):
    """Generate realistic product name"""
    base_names = get_product_names(garment_type)
    base = random.choice(base_names)
    color = random.choice(COLORS)
    return f"{brand} {base} - {color}"

def seed_database():
    """Create 1000 realistic products"""
    print("=" * 70)
    print("Creating 1000 realistic fashion products...")
    print("=" * 70)
    print()
    
    existing = Product.objects.count()
    if existing > 0:
        print(f"Database already has {existing} products. Skipping.")
        return
    
    products = []
    seen_urls = set()
    
    for i in range(1000):
        brand = random.choice(BRANDS)
        garment_type = random.choice(GARMENT_TYPES)
        gender = random.choice(GENDERS)
        retailer = random.choice(RETAILERS)
        
        product_name = generate_product_name(garment_type, brand)
        price = round(random.uniform(20, 500), 2)
        
        # Generate unique URL
        counter = 1
        base_url = f"https://example-fashion.com/product/{brand.lower()}-{garment_type}-{i}"
        product_url = base_url
        while product_url in seen_urls:
            product_url = f"{base_url}-{counter}"
            counter += 1
        seen_urls.add(product_url)
        
        product = Product(
            brand=brand,
            product_name=product_name,
            garment_type=garment_type,
            gender=gender,
            material=random.choice(['Cotton', 'Polyester', 'Wool', 'Linen', 'Silk', 'Blend']),
            price_amount=price,
            price_currency='USD',
            retailer=retailer,
            product_url=product_url,
            image_url=f"https://example-fashion.com/images/{brand.lower()}-{i}.jpg",
        )
        products.append(product)
        
        if (i + 1) % 100 == 0:
            print(f"  Created {i + 1} products...")
    
    # Bulk create
    Product.objects.bulk_create(products, batch_size=100)
    
    # Add sizes to each product
    print("\nAdding sizes to products...")
    for idx, product in enumerate(Product.objects.all(), 1):
        garment_type = product.garment_type
        sizes = SIZES_MAP.get(garment_type, ['One Size'])
        
        for size in sizes:
            Size.objects.create(product=product, size=size)
        
        if idx % 200 == 0:
            print(f"  Added sizes for {idx} products...")
    
    total = Product.objects.count()
    with_brand = Product.objects.exclude(brand='Unknown').count()
    with_sizes = Product.objects.filter(sizes__isnull=False).distinct().count()
    
    print()
    print("=" * 70)
    print(f"✓ Successfully created: 1000 products")
    print(f"✓ Total products in database: {total}")
    print(f"✓ Products with brand: {with_brand}")
    print(f"✓ Products with sizes: {with_sizes}")
    print("=" * 70)
    
    # Show samples
    print("\nSample products (first 5):")
    for i, p in enumerate(Product.objects.all()[:5], 1):
        sizes = ', '.join([s.size for s in p.sizes.all()])
        print(f"{i}. {p.product_name[:45]:45} | Brand: {p.brand:15} | Sizes: {sizes}")

if __name__ == '__main__':
    seed_database()
