import os
import faiss
import pickle
import numpy as np
import base64
from api_app.services.fashion_clip_service import FashionCLIPService

INDEX_FILE = "fashion_index.faiss"
METADATA_FILE = "metadata.pkl"

class FashionIndexer:
    def __init__(self):
        self.index = None
        self.metadata = []
        self.clip_service = FashionCLIPService()

    def build_index(self, image_folder, product_list):
        embeddings = []
        valid_metadata = []

        print(f"Encoding {len(product_list)} items...")

        for data in product_list:
            try:
                img_path = os.path.join(image_folder, data['image_filename'])

                if not os.path.exists(img_path):
                    print(f"{img_path} not found. Skipping.")
                    continue

                with open(img_path, "rb") as image_file:
                    base64_string = base64.b64encode(image_file.read()).decode('utf-8')

                vector = self.clip_service.get_embedding(base64_string)

                if any(v != 0 for v in vector):
                    embeddings.append(np.array(vector).astype('float32'))

                    valid_metadata.append({
                        "id": data['id'],
                        "url": data['url'],
                        "brand": data['brand'],
                        "price": data['price']
                    })
                    print(f"Indexed: {data['brand']} - {data['image_filename']}")
                else:
                    print(f"Skipping {data['id']}: Model returned zero vector.")

            except Exception as e:
                product_id = data.get('id', 'unknown')
                print(f"Skipping product {product_id} due to error: {e}")

            except Exception as e:
                product_id = data.get('id', 'unknown')
                print(f"Skipping product {product_id} due to error: {e}")

        if not embeddings:
            print("Error: No embeddings were generated. Index not built.")
            return

        embeddings_np = np.array(embeddings).astype('float32')
        dimension = embeddings_np.shape[1]

        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings_np)
        self.metadata = valid_metadata

        self.save_index()

    def save_index(self):
        faiss.write_index(self.index, INDEX_FILE)
        with open(METADATA_FILE, 'wb') as f:
            pickle.dump(self.metadata, f)

    def load_index(self):
        if os.path.exists(INDEX_FILE):
            self.index = faiss.read_index(INDEX_FILE)
            with open(METADATA_FILE, 'rb') as f:
                self.metadata = pickle.load(f)
            return True
        return False