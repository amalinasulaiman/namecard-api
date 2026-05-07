from pathlib import Path

from ollama import chat

from app.schemas import ExtractedCard

PROMPT = """You are extracting structured contact information from a business card image.

Look at the card and extract:
- name: the person's full name
- email: their email address
- phone: their phone number, keep the original formatting (do not normalize)
- company: the company or organization name
- title: their job title or role
- social_media: a mapping from lowercase platform name to the handle or URL
  exactly as printed. Use platform keys like: linkedin, twitter, instagram,
  github, facebook, tiktok, youtube, website.

Rules:
- Use null for any field that is not clearly visible.
- Do not invent, infer, or guess. If unsure, return null.
- For social_media, only include platforms actually shown on the card.
- Return strictly valid JSON matching the provided schema.
"""


def extract_card(image_path: str | Path, model: str = "qwen2.5vl:7b") -> ExtractedCard:
    response = chat(
        model=model,
        messages=[
            {
                "role": "user",
                "content": PROMPT,
                "images": [str(image_path)],
            }
        ],
        format=ExtractedCard.model_json_schema(),
        options={"temperature": 0, "num_ctx": 4096},
    )
    return ExtractedCard.model_validate_json(response.message.content)
