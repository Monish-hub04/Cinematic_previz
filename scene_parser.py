import os
import re
import json
import spacy
import google.generativeai as genai

# Setup spaCy for basic tokenization
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = spacy.blank("en")

def preprocess_text(text: str) -> str:
    """Lightweight pre-processing using spaCy for basic tokenization."""
    doc = nlp(text)
    # Re-join tokens. This normalizes whitespace and isolates punctuation.
    return " ".join([token.text for token in doc])

def extract_json_from_response(response_text: str) -> dict:
    """Robust JSON extraction using regex as a fallback if plain parsing fails."""
    try:
        # First attempt: direct parsing (assuming API returned only raw JSON)
        return json.loads(response_text)
    except json.JSONDecodeError:
        # Fallback: look for JSON-like structure within the text
        # Match anything from first '{' to last '}'
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            json_str = match.group(0)
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                raise ValueError(f"Failed to parse extracted JSON: {e}\nExtracted string: {json_str}")
        else:
            raise ValueError(f"No JSON object found in response:\n{response_text}")

def parse_scene(text: str) -> dict:
    """
    Parses a cinematic scene description into a structured JSON dictionary
    using the Gemini API, maintaining the existing schema.
    """
    # 1. SpaCy Pre-processing
    processed_text = preprocess_text(text)
    
    # 2. Configure Gemini API
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set. Please set it before running.")
    
    genai.configure(api_key=api_key)
    
    # Using the latest Gemini Flash as 1.5-flash is no longer explicitly listed
    model = genai.GenerativeModel("gemini-flash-latest")
    
    # 3. Construct Prompt
    prompt = f"""
You are a cinematic pre-visualization parser. Your task is to extract a 3D scene representation from the provided text.
Return ONLY raw JSON with no markdown formatting (e.g., do not wrap in ```json ... ```) and no additional text.

The JSON schema must contain the following keys:
- entities: A list of objects. Each object must have:
    - type: String. MUST be one of: "cube", "sphere", "cylinder", "plane", "cone".
    - position: [x, y, z] list of floats (in Blender meter units).
    - scale: [x, y, z] list of floats.
    - rotation: [x, y, z] list of floats (in degrees).
    - material: String (e.g., "matte", "glossy").
    - color: String (Hex color code, e.g., "#FF0000").
- lighting: An object with:
    - type: String (e.g., "point", "sun", "spot").
    - position: [x, y, z] list of floats.
    - intensity: float.
    - color: Hex color code.
- camera: An object with:
    - position: [x, y, z] list of floats.
    - rotation: [x, y, z] list of floats.
    - fov: float (field of view).
    - movement: String. One of: "static", "pan_left", "pan_right", "pan_up", "pan_down", "zoom_in", "zoom_out", "orbit". Infer based on description.

Text to parse:
"{processed_text}"
"""
    
    # 4. Generate content from Gemini
    response = model.generate_content(prompt)
    
    # 5. Extract and validate JSON
    parsed_json = extract_json_from_response(response.text)
    return parsed_json
