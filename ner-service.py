from fastapi import FastAPI
from pydantic import BaseModel
import spacy

# --------------------
# Load scispaCy model
# --------------------
nlp = spacy.load("en_core_sci_md")

# --------------------
# FastAPI setup
# --------------------
app = FastAPI(title="Medical NER Service")

class TextRequest(BaseModel):
    text: str

# --------------------
# NER endpoint
# --------------------
@app.post("/ner")
async def extract_entities(request: TextRequest):
    doc = nlp(request.text)
    
    entities = []
    for ent in doc.ents:
        entities.append({
            "text": ent.text,
            "label": ent.label_
        })

    # Example structure: You can customize keys based on your needs
    structured_data = {
        "entities": entities,
        "entity_count": len(entities)
    }

    return structured_data

# --------------------
# Health check
# --------------------
@app.get("/health")
async def health_check():
    return {"status": "running"}
