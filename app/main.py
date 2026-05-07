import io
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from PIL import Image, ImageOps
from sqlmodel import Session

from app.db import get_session, init_db
from app.extractor import extract_card
from app.models import Card

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Namecard API", lifespan=lifespan)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/cards", response_model=Card)
async def create_card(
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
) -> Card:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")

    image_id = uuid.uuid4().hex
    image_path = UPLOAD_DIR / f"{image_id}.jpg"

    raw = await file.read()
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
    image.convert("RGB").save(image_path, "JPEG", quality=92)

    extracted = extract_card(image_path)

    card = Card(**extracted.model_dump(), image_path=str(image_path))
    session.add(card)
    session.commit()
    session.refresh(card)
    return card
