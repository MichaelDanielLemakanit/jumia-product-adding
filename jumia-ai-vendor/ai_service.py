import base64
import json
import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def encode_image(image_file):
    """Convert file stream to base64 string."""
    return base64.b64encode(image_file.read()).decode('utf-8')

def generate_product_details(image_file):
    """Sends image to GPT-4o Vision API to generate Jumia-compliant title and description."""
    base64_image = encode_image(image_file)
    
    prompt = """
    Analyze this product image and output a JSON object with:
    1. "title": SEO title formatted as [Brand/Generic Name] + [Model/Key Feature] + [Color/Type] (Max 60 chars).
    2. "category": Suggested Jumia product category.
    3. "description": A short bulleted HTML formatted description (<p>, <ul>, <li>) covering main features.
    4. "specifications": A short list of key specifications (e.g. material, size, color).

    Return ONLY valid JSON matching this structure:
    {
        "title": "string",
        "category": "string",
        "description": "string",
        "specifications": {"key": "value"}
    }
    """

    response = client.chat.completions.create(
        model="gpt-4o",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        max_tokens=800
    )

    content = response.choices[0].message.content
    return json.loads(content)