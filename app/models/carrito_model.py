from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Carrito(Base):
    __tablename__ = "carrito"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    cantidad = Column(Integer, default=1)
    fecha_agregado = Column(DateTime(timezone=True), server_default=func.now())
    user = relationship("User")
    producto = relationship("Product")
