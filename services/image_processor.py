import os
import sys
import base64

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

vision_llm = ChatGroq(
    model="meta-llama/llama-4-scout-17b-16e-instruct",
    api_key=os.getenv("GROQ_API_KEY")
)

def encode_image(image_path: str) -> tuple[str, str]:
    """Encode image to base64 and detect mime type."""
    ext = os.path.splitext(image_path)[1].lower()
    mime_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }
    mime_type = mime_map.get(ext, "image/jpeg")
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return encoded, mime_type


def analyze_image(image_path: str) -> str:
    """Send image to Groq Llama 4 and get complaint-relevant analysis."""
    encoded, mime_type = encode_image(image_path)

    message = HumanMessage(content=[
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:{mime_type};base64,{encoded}"
            }
        },
        {
            "type": "text",
            "text": """You are analyzing proof submitted for a ride-hailing complaint.

Carefully examine this image and extract any relevant evidence such as:
- Fare or receipt details (amount charged, expected amount)
- Route or map showing deviation
- Chat screenshots showing rude behavior
- Any other evidence relevant to the complaint

Provide a clear, concise factual summary of what you see.
Do not make assumptions — only describe what is visible."""
        }
    ])

    response = vision_llm.invoke([message])
    return response.content


def process_user_input(message: str, image_paths: list[str] = []) -> str:
    """
    Combine user message with image analysis context.
    Called before passing input to the agent.
    """
    if not image_paths:
        return message

    context = message
    for image_path in image_paths:
        if os.path.isfile(image_path):
            print(f"🔍 Analyzing proof image: {os.path.basename(image_path)}")
            analysis = analyze_image(image_path)
            context += f"\n\n[Proof Analysis for {os.path.basename(image_path)}: {analysis}]"
        else:
            print(f"⚠️ Image not found: {image_path}")

    return context
