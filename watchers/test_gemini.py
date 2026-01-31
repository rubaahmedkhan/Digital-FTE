"""Test Gemini API connection and list available models."""

import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("ERROR: GEMINI_API_KEY not set in .env file")
    exit(1)

print(f"Using API key: {api_key[:20]}...")
print()

try:
    # Initialize client
    client = genai.Client(api_key=api_key)
    print("[OK] Gemini client initialized successfully")
    print()

    # List available models
    print("Available models:")
    print("-" * 60)
    models = client.models.list()
    for model in models:
        print(f"- {model.name}")
        if hasattr(model, 'display_name'):
            print(f"  Display name: {model.display_name}")
        if hasattr(model, 'supported_generation_methods'):
            print(f"  Methods: {model.supported_generation_methods}")
        print()

    # Try a simple generation
    print("-" * 60)
    print("Testing content generation...")
    print()

    response = client.models.generate_content(
        model='gemini-1.5-flash-latest',
        contents="Say 'Hello, I am Gemini AI!' in a friendly way."
    )

    print(f"Response: {response.text}")
    print()
    print("[OK] Gemini API is working!")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
