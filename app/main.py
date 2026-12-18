from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from app.engine import EngineError, ImageEngine

engine = ImageEngine()


@asynccontextmanager
async def lifespan(app):
    engine.start()
    yield
    engine.stop()


app = FastAPI(title="image-gen", lifespan=lifespan)


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000, pattern=r"\S")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "index.html")


@app.post("/generate", response_class=Response, responses={200: {"content": {"image/png": {}}}})
def generate(request: GenerateRequest):
    try:
        image = engine.generate(request.prompt)
    except EngineError as error:
        raise HTTPException(status_code=503, detail=str(error))
    return Response(image, media_type="image/png")
