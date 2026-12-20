import hashlib
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

WEB = Path(__file__).resolve().parent / "web"
Pixel = Annotated[int, Field(strict=True, ge=0, le=16)]


class Image(BaseModel):
    model_config = ConfigDict(extra='forbid')
    pixels: list[Pixel] = Field(min_length=64, max_length=64)


class Prediction(BaseModel):
    predicted_digit: int = Field(ge=0, le=9)
    model_version: str


@asynccontextmanager
async def lifespan(app):
    root = Path(__file__).resolve().parents[1] / 'release'
    info = json.loads((root / 'manifest.json').read_text())
    path = root / 'model.pkl'
    if hashlib.sha256(path.read_bytes()).hexdigest() != info['model_sha256']:
        raise ValueError('Modelo alterado')
    app.state.info = info
    app.state.model = joblib.load(path)
    yield


app = FastAPI(title='DigitVision', lifespan=lifespan)


@app.get('/health')
def health():
    return dict(status='ok', model_version=app.state.info['model_version'])


@app.post('/predict', response_model=Prediction)
def predict(image: Image):
    frame = pd.DataFrame([image.pixels], columns=app.state.info['columns'])
    return Prediction(predicted_digit=int(app.state.model.predict(frame)[0]),
                      model_version=app.state.info['model_version'])


@app.get('/', include_in_schema=False)
def dashboard():
    return FileResponse(WEB / 'index.html', headers={'Cache-Control': 'no-cache'})


app.mount('/assets', StaticFiles(directory=WEB), name='assets')
