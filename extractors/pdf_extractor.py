import fitz
from extractors.image_extractor import extract_text_from_image

def extract_pdf(file):
    doc = fitz.open(stream=file.read(), filetype="pdf")

    final_markdown = ""

    for page_index, page in enumerate(doc):
        page_text = page.get_text("text")

        image_descriptions = []

        for img in page.get_images(full=True):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]

            desc = extract_text_from_image(image_bytes)
            if desc:
                image_descriptions.append(desc)

        # 🔥 Merge BEFORE markdown
        combined = f"""
Text Content:
{page_text}

Image Insights:
{" ".join(image_descriptions)}
"""

        # 🔥 Convert to markdown
        final_markdown += f"\n\n## Page {page_index+1}\n{combined}\n"

    return final_markdown