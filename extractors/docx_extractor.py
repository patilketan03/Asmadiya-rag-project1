from docx import Document
from extractors.image_extractor import extract_text_from_image

def extract_docx(file):
    doc = Document(file)

    text = ""
    image_descriptions = []

    for para in doc.paragraphs:
        text += para.text + "\n"

    for rel in doc.part.rels.values():
        if "image" in rel.target_ref:
            image_bytes = rel.target_part.blob
            desc = extract_text_from_image(image_bytes)

            if desc:
                image_descriptions.append(desc)

    combined = f"""
Text Content:
{text}

Image Insights:
{" ".join(image_descriptions)}
"""

    return f"## Document\n{combined}"