import os
from api_app.services.fashion_clip_service import FashionCLIPService
from vector_search import FashionIndexer # The class we wrote earlier

def run_indexing():
    indexer = FashionIndexer()

    IMAGE_FOLDER = "tests/test_images"

    test_products = [
        {
            "id": 1,
            "image_filename": "test_dress.jpg",
            "url": "https://zara.com/dress",
            "brand": "Zara",
            "price": "49.99"
        },
        {
            "id": 2,
            "image_filename": "tsirt_test.jpeg",
            "url": "https://hm.com/shirt",
            "brand": "H&M",
            "price": "19.99"
        }
    ]

    if not os.path.exists(IMAGE_FOLDER):
        print(f"Error: the folder '{IMAGE_FOLDER}' does not exist.")
        return

    print("Starting indexing process...")
    indexer.build_index(IMAGE_FOLDER, test_products)
    print("Success.")

if __name__ == "__main__":
    run_indexing()