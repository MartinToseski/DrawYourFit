import torch
from PIL import Image
import io
import base64
import numpy as np
from transformers import CLIPModel, CLIPProcessor

class FashionCLIPService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FashionCLIPService, cls).__new__(cls)
            cls._instance._load_model()
        return cls._instance

    def _load_model(self):
        self.model_name = "patrickjohncyh/fashion-clip"
        # FORCE float32 - This is the most important line for Mac stability
        self.model = CLIPModel.from_pretrained(self.model_name, torch_dtype=torch.float32)
        self.processor = CLIPProcessor.from_pretrained(self.model_name)

        self.device = "cpu"
        self.model.to(self.device)
        self.model.eval()

    def get_embedding(self, base64_image: str):
        image_data = base64.b64decode(base64_image.strip())
        image = Image.open(io.BytesIO(image_data)).convert("RGB")

        # Explicitly tell the processor NOT to use half-precision
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        inputs['pixel_values'] = inputs['pixel_values'].to(torch.float32)

        with torch.no_grad():
            # Use the most direct way to get features, avoiding the pooling object bug
            vision_outputs = self.model.vision_model(**inputs)
            pooled_output = vision_outputs.pooler_output
            # Manually apply the projection
            image_features = self.model.visual_projection(pooled_output)

        vector = image_features.detach().cpu().numpy().flatten()

        # REMOVE THE RANDOM NOISE FALLBACK
        # We want to see if the model is actually working now
        norm = np.linalg.norm(vector, ord=2)

        if norm > 1e-12:
            vector = vector / norm
            print(f"DEBUG: Model Active! Norm: {norm}")
        else:
            # If we hit this, the model weights are truly not activating
            print("DEBUG: Model still producing zeros.")
            return [0.0] * 512

        return vector.tolist()