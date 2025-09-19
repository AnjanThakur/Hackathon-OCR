from flask import Flask, request, jsonify
import spacy
import scispacy
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import os
import tempfile
import magic  # Add this import for file type detection (install via pip if needed: pip install python-magic)

pytesseract.pytesseract.tesseract_cmd = r"C:/Program Files/Tesseract-OCR/tesseract.exe"
# Load SciSpacy model (ensure it's installed)
nlp = spacy.load("en_core_sci_md")

app = Flask(__name__)

def ocr_pdf_or_image(file_path):
    text_blocks = []
    # Detect file type for robustness (fallback if no extension)
    file_type = magic.from_file(file_path, mime=True)
    is_pdf = file_path.lower().endswith('.pdf') or 'pdf' in file_type.lower()

    if is_pdf:
        # Convert PDF to images (all pages)
        images = convert_from_path(file_path)
        for i, img in enumerate(images, start=1):
            page_text = pytesseract.image_to_string(img)
            text_blocks.append({"page": i, "text": page_text})
    else:
        # Treat as image
        img = Image.open(file_path)
        page_text = pytesseract.image_to_string(img)
        text_blocks.append({"page": 1, "text": page_text})
    return text_blocks

def extract_entities(text):
    doc = nlp(text)
    return [{'text': ent.text, 'label': ent.label_} for ent in doc.ents]

@app.route('/extract-entities', methods=['POST'])
def extract_entities_endpoint():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    file_ext = os.path.splitext(file.filename)[1]  # e.g., '.pdf', '.jpg'

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
        file_path = tmp_file.name
        file.save(file_path)
    print(f"Saved temp file at: {file_path}")

    try:
        # OCR extraction
        pages = ocr_pdf_or_image(file_path)

        # Extract entities per page and preserve structure
        structured_pages = []
        for page in pages:
            entities = extract_entities(page["text"])
            structured_pages.append({
                "page": page["page"],
                "text": page["text"],
                "entities": entities
            })

    except Exception as e:
        print("OCR processing failed:", e)
        os.unlink(file_path)
        return jsonify({'error': f"OCR failed: {str(e)}"}), 500

    # Cleanup
    os.unlink(file_path)

    return jsonify({
        "filename": file.filename,
        "pages": structured_pages
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)