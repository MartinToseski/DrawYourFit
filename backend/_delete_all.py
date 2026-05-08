from api_app.models import Product

deleted, _ = Product.objects.all().delete()
print(f'Deleted {deleted} products')
print(f'Remaining: {Product.objects.count()}')
