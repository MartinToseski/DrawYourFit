from api_app.models import Product

print('Database verification:')
print('='*70)
print('Total products:', Product.objects.count())
print()

print('Sample products:')
for i, p in enumerate(Product.objects.all()[:10], 1):
    print(f'{i}. {p.product_name[:50]} | {p.garment_type} | ${p.price_amount} {p.price_currency}')

print()
print('Garment type distribution:')
types = Product.objects.values('garment_type').distinct().order_by('garment_type')
for gt in types:
    count = Product.objects.filter(garment_type=gt['garment_type']).count()
    print(f'  - {gt["garment_type"]}: {count}')
