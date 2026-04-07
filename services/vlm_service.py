from transformers import LlavaForConditionalGeneration, AutoProcessor
from PIL import Image
import torch

model_id = "llava-hf/llava-1.5-7b-hf"

model = LlavaForConditionalGeneration.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(model_id)


def describe_image(image: Image.Image):
    prompt = """
Analyze this image and provide:
1. Visible text (if any)
2. Detailed description
3. Important objects
4. Context
"""

    inputs = processor(
        text=prompt,
        images=image,
        return_tensors="pt"
    ).to("cuda")

    output = model.generate(**inputs, max_new_tokens=200)

    return processor.decode(output[0], skip_special_tokens=True)