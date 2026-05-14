from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.database import engine, Base
from app.models import carrito_model, pedido_model, pago_model

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PetCare Shop API",
    description="Plataforma de suscripcion mensual de alimentos y productos para mascotas",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/", tags=["Root"])
def root():
    return {"message": "PetCare Shop API"}
