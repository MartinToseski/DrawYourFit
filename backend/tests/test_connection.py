import requests
import base64
import os

image_path = "tests/test_images/tsirt_test.jpeg"

if not os.path.exists(image_path):
    print(f"Error: Could not find {image_path}.")
else:
    with open(image_path, "rb") as image_file:
        img_str = base64.b64encode(image_file.read()).decode()

    url = "http://127.0.0.1:8000/api/embed/"
    try:
        response = requests.post(url, json={"image_base64": img_str})
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            embedding = response.json().get('embedding', [])
            first_five = embedding[:5]
            if all(v == 0.0 for v in first_five):
                print("Warning: received success, but values are still all 0.0.")
            else:
                print("Success. Real embedding received.")
                print(f"First 5 values: {first_five}")
        else:
            print(f"Error Message: {response.text}")
    except Exception as e:
        print(f"Connection failed: {e}")