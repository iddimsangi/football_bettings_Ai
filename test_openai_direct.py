#!/usr/bin/env python3

import openai
import os
from dotenv import load_dotenv

load_dotenv()

# Test OpenAI API directly
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

try:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello! Just testing the API. Respond with 'API is working!'"}],
        max_tokens=50
    )
    print("✅ OpenAI API Test Success!")
    print(f"Response: {response.choices[0].message.content}")
    print(f"Model used: {response.model}")
    print(f"Tokens used: {response.usage.total_tokens}")
    
except Exception as e:
    print(f"❌ OpenAI API Test Failed: {e}")
