from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
import logging

# Import OCR router
from app.routers import ocr

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="FastAPI Starter with OCR",
    description="FastAPI application with OCR capabilities",
    version="1.0.0"
)

# Include OCR router
app.include_router(ocr.router, prefix="/api", tags=["OCR"])


class Item(BaseModel):
    item_id: int


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return FileResponse('favicon.ico')


@app.get("/item/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}


@app.get("/items/")
async def list_items():
    return [{"item_id": 1, "name": "Foo"}, {"item_id": 2, "name": "Bar"}]


@app.post("/items/")
async def create_item(item: Item):
    return item
