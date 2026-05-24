"""
Django management command to seed products from CSV or generate realistic data
Approach 1: Import from CSV with real product data
Approach 2: Generate realistic synthetic data with proper fields
"""

import os
import csv
from django.core.management.base import BaseCommand
from api_app.models import Product, Size

class Command(BaseCommand):
    help = 'Seed products from CSV or generate realistic data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv',
            type=str,
            help='Path to CSV file with columns: name, brand, price, currency, retailer, product_url, image_url, garment_type, gender, material, sizes',
        )

    def handle(self, *args, **options):
        csv_file = options.get('csv')
        
        self.stdout.write(self.style.SUCCESS("=" * 70))
        
        if csv_file and os.path.exists(csv_file):
            self.stdout.write(f"Importing from CSV: {csv_file}")
            self.seed_from_csv(csv_file)
        else:
            self.show_help()

    def show_help(self):
        """Show usage information"""
        self.stdout.write(self.style.WARNING("""
OPTIONS FOR GETTING REAL PRODUCT DATA:

1. USE CSV FILE (Recommended for real data)
   Create a CSV with columns: name, brand, price, currency, retailer, 
   product_url, image_url, garment_type, gender, material, sizes
   
   Command:
   $ python manage.py seed_products_1000 --csv products.csv
   
   Example CSV row:
   Nike Air Max,Nike,99.99,USD,Nike.com,https://nike.com/air-max,
   https://image.jpg,shoe,unisex,Synthetic,6|7|8|9|10

2. USE REALISTIC SYNTHETIC DATA (Fast & reliable)
   $ python _simple_seed_1000.py
   
   This creates 1000 products with proper data structure.
   Perfect for development/testing.

3. SCRAPE REAL RETAILER URLS (Advanced)
   $ python manage.py scrape_products --retailer ASOS --urls <url1> <url2>...
   
   Requires: Working product URLs from: ASOS, H&M, Uniqlo, Zappos, etc.

4. FIND REAL DATA
   - Retailers with accessible data: ASOS, H&M, Uniqlo, Forever 21
   - Public APIs: Some retailers expose product APIs
   - Open data: Fashion datasets on GitHub
   - Affiliate feeds: Some fashion brands provide data feeds
        """))
        
        self.stdout.write(self.style.SUCCESS("=" * 70))

    def seed_from_csv(self, csv_file):
        """Import products from CSV file"""
        self.stdout.write(f"Reading CSV: {csv_file}\n")
        
        created = 0
        failed = 0
        required_fields = ['name', 'brand', 'price', 'retailer', 'product_url']
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                if not reader.fieldnames:
                    self.stdout.write(self.style.ERROR("CSV file is empty"))
                    return
                
                for row_num, row in enumerate(reader, 2):  # Start at 2 (after header)
                    try:
                        # Validate required fields
                        missing = [field for field in required_fields if not row.get(field)]
                        if missing:
                            self.stdout.write(f"  ! Row {row_num}: Missing {missing}")
                            failed += 1
                            continue
                        
                        # Extract and parse sizes (comma or pipe separated)
                        sizes_str = row.get('sizes', 'One Size')
                        sizes = [s.strip() for s in sizes_str.replace('|', ',').split(',')]
                        sizes = [s for s in sizes if s]  # Remove empty
                        
                        # Create product
                        product = Product.objects.create(
                            brand=str(row.get('brand', 'Unknown'))[:200],
                            product_name=str(row.get('name', 'Unknown'))[:400],
                            garment_type=row.get('garment_type', 'other'),
                            gender=row.get('gender', 'unisex'),
                            material=row.get('material', 'Unknown')[:200],
                            price_amount=float(row.get('price', 0)),
                            price_currency=str(row.get('currency', 'USD'))[:10],
                            retailer=str(row.get('retailer', 'Unknown'))[:200],
                            product_url=row.get('product_url', ''),
                            image_url=row.get('image_url', ''),
                        )
                        
                        # Add sizes
                        for size in sizes:
                            Size.objects.create(product=product, size=size)
                        
                        created += 1
                        if created % 10 == 0:
                            self.stdout.write(f"  Created {created} products...")
                        
                    except ValueError as e:
                        self.stdout.write(f"  ! Row {row_num}: Invalid price format - {e}")
                        failed += 1
                    except Exception as e:
                        self.stdout.write(f"  ! Row {row_num}: {e}")
                        failed += 1
        
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"CSV file not found: {csv_file}"))
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to read CSV: {e}"))
            return
        
        total = Product.objects.count()
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=" * 70))
        self.stdout.write(self.style.SUCCESS(f"✓ Successfully imported: {created} products"))
        if failed > 0:
            self.stdout.write(self.style.WARNING(f"✗ Failed: {failed} products"))
        self.stdout.write(self.style.SUCCESS(f"✓ Total products in database: {total}"))
        self.stdout.write(self.style.SUCCESS("=" * 70))
