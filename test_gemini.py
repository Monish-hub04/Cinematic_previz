import os
import google.generativeai as genai

api_key = 'AIzaSyDBjD9DULbarjK4yyC1DMPI_2CcI1je9GM'
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-1.5-flash")

try:
    print("Sending test request to Gemini...")
    response = model.generate_content("Say 'Gemini is working'")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Gemini API Error: {e}")
