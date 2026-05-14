from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class EstadoPedidoEnum(str, enum.Enum):
    pendiente = "pendiente"
    enviado = "enviado"
    entregado = "entregado"
    cancelado = "cancelado"

class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total = Column(Float, nullable=False)
    estado = Column(Enum(EstadoPedidoEnum), default=EstadoPedidoEnum.pendiente)
    direccion_entrega = Column(String(255), nullable=True)
    mp_preference_id = Column(String(255), nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    user = relationship("User")
    items = relationship("PedidoItem", back_populates="pedido")

class PedidoItem(Base):
    __tablename__ = "pedido_items"
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)
    pedido = relationship("Pedido", back_populates="items")
    producto = relationship("Product")
