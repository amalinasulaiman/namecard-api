from typing import Optional

from pydantic import BaseModel, Field


class ExtractedCard(BaseModel):
    """Schema returned by Gemma 3 vision extraction. Used as the JSON schema
    passed to Ollama via the `format=` parameter."""

    name: Optional[str] = Field(None, description="Full name of the person")
    email: Optional[str] = Field(None, description="Primary email address")
    phone: Optional[str] = Field(
        None, description="Primary phone number, kept in original format"
    )
    company: Optional[str] = Field(None, description="Company or organization name")
    title: Optional[str] = Field(None, description="Job title or role")
    social_media: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Lowercase platform name to handle or URL. Only include platforms "
            "actually printed on the card. Example: "
            '{"linkedin": "in/janedoe", "twitter": "@jane"}'
        ),
    )
