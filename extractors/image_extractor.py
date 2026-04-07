from PIL import Image
import io
from services.vlm_service import describe_image

def extract_text_from_image(image_bytes):
    try:
        image = Image.open(io.BytesIO(image_bytes))
        return describe_image(image)
    except:
        return ""