import os
import base64
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.categorizer import categorize
from app.duplicate import find_duplicate
from app.priority import score_priority
from app.summarizer import summarize
from app.image_categorizer import categorize_image
from app.moderation import moderate_text

app = FastAPI(title="Complaint AI Service")

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


class Cat(BaseModel):
    id: str
    name: str
    description: str = ""


class CategorizeIn(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    categories: list[Cat] = Field(default_factory=list)


class CategorizeImageIn(BaseModel):
    image_base64: str
    mime_type: str = "image/jpeg"
    text: str = ""
    categories: list[Cat] = Field(default_factory=list)


class Candidate(BaseModel):
    id: str
    text: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    upvotes: int = 0


class AnalyzeIn(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    category: str = ""
    lat: Optional[float] = None
    lng: Optional[float] = None
    address: str = ""
    candidates: list[Candidate] = Field(default_factory=list)


class ModerateIn(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/categorize")
def cat(body: CategorizeIn):
    return categorize(body.text, [category.model_dump() for category in body.categories])


@app.post("/categorize-image")
def cat_image(body: CategorizeImageIn):
    try:
        image_bytes = base64.b64decode(body.image_base64, validate=True)
    except Exception:
        raise HTTPException(status_code=400, detail="invalid base64 image")
    return categorize_image(
        image_bytes,
        body.mime_type,
        [category.model_dump() for category in body.categories],
        body.text,
    )


@app.post("/analyze")
def analyze(body: AnalyzeIn):
    candidates = [candidate.model_dump() for candidate in body.candidates]
    duplicate = find_duplicate(body.text, body.lat, body.lng, candidates)
    upvotes = 0
    if duplicate:
        matching = next(
            (candidate for candidate in body.candidates if candidate.id == duplicate["duplicate_of"]),
            None,
        )
        upvotes = (matching.upvotes if matching else 0) + 1
    priority = score_priority(body.text, upvotes)
    return {
        "duplicate": duplicate,
        **priority,
        "summary": summarize(body.text, body.category, body.address),
    }


@app.post("/moderate")
def moderate(body: ModerateIn):
    try:
        return moderate_text(body.text)
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Moderation is temporarily unavailable. Please try again.",
        )
