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
        self.model = CLIPModel.from_pretrained(self.model_name, torch_dtype=torch.float32)
        self.processor = CLIPProcessor.from_pretrained(self.model_name)

        self.device = "cpu"
        self.model.to(self.device)
        self.model.eval()

    def get_embedding(self, image):
        if not isinstance(image, Image.Image):
            raise ValueError("Expected PIL Image input.")

        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        inputs['pixel_values'] = inputs['pixel_values'].to(torch.float32)

        with torch.no_grad():
            vision_outputs = self.model.vision_model(**inputs)
            pooled_output = vision_outputs.pooler_output
            image_features = self.model.visual_projection(pooled_output)

        vector = image_features.detach().cpu().numpy().flatten()

        norm = np.linalg.norm(vector, ord=2)

        if norm > 1e-12:
            vector = vector / norm
            print(f"Model Active! Norm: {norm}")
        else:
            print("Model still producing zeros.")
            return [0.0] * 512

        return vector.tolist()