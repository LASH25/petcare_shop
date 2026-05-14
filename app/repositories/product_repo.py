from sqlalchemy.orm import Session
from app.models.product_model import Product
from typing import Optional

def get_all_products(db: Session, animal: Optional[str] = None, categoria: Optional[str] = None):
    query = db.query(Product).filter(Product.activo == True)
    if animal:
        query = query.filter(Product.animal == animal)
    if categoria:
        query = query.filter(Product.categoria == categoria)
    return query.all()

def get_product_by_id(db: Session, product_id: int):
    return db.query(Product).filter(Product.id == product_id).first()

def create_product(db: Session, product: Product):
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def update_product(db: Session, product: Product):
    db.commit()
    db.refresh(product)
    return product

def delete_product(db: Session, product: Product):
    product.activo = False
    db.commit()
