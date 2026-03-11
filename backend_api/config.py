from tkinter import Image

from dotenv import load_dotenv
import os
import google.generativeai as genai
import PIL.Image

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")
img = PIL.Image.open("../test_drawing.png")

response = model.generate_content(
    ["Describe this clothing item", img]
)
print(response.text)