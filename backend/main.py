from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.collector import collect_products
from backend.config import FRONTEND_DIR
from backend.db import all_products, get_product, init_db, replace_products

app = FastAPI(title="Dell Products Explorer")
app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/products")
def products():
    return all_products()


@app.get("/api/products/{product_id}")
def product(product_id: int):
    return get_product(product_id)


@app.post("/api/refresh")
def refresh():
    collected_at, products = collect_products(limit=5)
    replace_products(collected_at, products)
    return {"collected_at": collected_at, "count": len(products)}


@app.get("/{path:path}")
def frontend(path: str = ""):
    return FileResponse(FRONTEND_DIR / "index.html")
