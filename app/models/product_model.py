from sqlalchemy import Column, Integer, String, Float, Boolean, Text, Enum
from app.core.database import Base
import enum

class CategoriaEnum(str, enum.Enum):
    alimento = "alimento"
    snack = "snack"
    juguete = "juguete"
    accesorio = "accesorio"

class AnimalEnum(str, enum.Enum):
    perro = "perro"
    gato = "gato"
    conejo = "conejo"
    ave = "ave"
    reptil = "reptil"
    otro = "otro"

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    descripcion = Column(Text, nullable=True)
    precio = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    categoria = Column(Enum(CategoriaEnum), nullable=False)
    animal = Column(Enum(AnimalEnum), nullable=False)
    imagen_url = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True)
