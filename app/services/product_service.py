from sqlalchemy.orm import Session
from app.models.product_model import Product
from app.schemas.product_schema import ProductCreate
from app.repositories import product_repo
from typing import Optional

def list_products(db: Session, animal: Optional[str] = None, categoria: Optional[str] = None):
    return product_repo.get_all_products(db, animal, categoria)

def get_product(db: Session, product_id: int):
    p = product_repo.get_product_by_id(db, product_id)
    if not p:
        raise ValueError("Producto no encontrado")
    return p

def create_product(db: Session, data: ProductCreate):
    product = Product(**data.model_dump())
    return product_repo.create_product(db, product)

def delete_product(db: Session, product_id: int):
    p = product_repo.get_product_by_id(db, product_id)
    if not p:
        raise ValueError("Producto no encontrado")
    product_repo.delete_product(db, p)
