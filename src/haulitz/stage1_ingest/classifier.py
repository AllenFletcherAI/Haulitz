from __future__ import annotations

import json
from google.genai import types
from haulitz.config import settings
from haulitz.stage2_extract.client import get_gemini_client

async def classify_document(file_bytes: bytes, mime_type: str) -> tuple[str, float]:
    """
    Classifies a document using the Gemini model.
    Returns a tuple of (doc_type, confidence).
    doc_type: 'rate_confirmation', 'bill_of_lading', 'proof_of_delivery', 'invoice', 'unknown'
    """
    client = get_gemini_client()
    
    prompt = (
        "Classify the given document into one of the following types: "
        "'rate_confirmation', 'bill_of_lading', 'proof_of_delivery', 'invoice', or 'unknown'. "
        "Return a JSON object with two fields: 'doc_type' (string) and 'confidence' (float between 0.0 and 1.0)."
    )
    
    schema = {
        "type": "OBJECT",
        "properties": {
            "doc_type": {"type": "STRING"},
            "confidence": {"type": "NUMBER"}
        },
        "required": ["doc_type", "confidence"]
    }
    
    part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)
    
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=schema,
        temperature=0.0
    )
    
    try:
        response = await client.aio.models.generate_content(
            model=settings.gemini_model_fast,
            contents=[part, prompt],
            config=config
        )
        data = json.loads(response.text)
        doc_type = data.get("doc_type", "unknown")
        confidence = float(data.get("confidence", 0.0))
        
        valid_types = {"rate_confirmation", "bill_of_lading", "proof_of_delivery", "invoice", "unknown"}
        if doc_type not in valid_types:
            doc_type = "unknown"
            
        return doc_type, confidence
    except Exception:
        return "unknown", 0.0
