from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user_schema import UserCreate, UserLogin, UserOut, Token
from app.schemas.product_schema import ProductCreate, ProductOut
from app.schemas.subscription_schema import SubscriptionCreate, SubscriptionOut
from app.services import user_service, product_service, subscription_service
from typing import List, Optional
import httpx

router = APIRouter()

# ─── AUTH ────────────────────────────────────────────────
@router.post("/auth/registro", response_model=UserOut, tags=["Auth"])
def registro(data: UserCreate, db: Session = Depends(get_db)):
    try:
        return user_service.register_user(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

class VerificarEmailData(BaseModel):
    email: str
    codigo: str

@router.post("/auth/verificar-email", tags=["Auth"])
def verificar_email(data: VerificarEmailData, db: Session = Depends(get_db)):
    try:
        user_service.verificar_email(db, data.email, data.codigo)
        return {"mensaje": "Correo verificado correctamente"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/auth/login", response_model=Token, tags=["Auth"])
def login(data: UserLogin, db: Session = Depends(get_db)):
    try:
        user = user_service.authenticate_user(db, data.email, data.password)
        token = user_service.create_token(user.id, user.rol)
        return {"access_token": token, "token_type": "bearer", "nombre": user.nombre, "direccion": user.direccion or ""}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

# ─── PRODUCTOS ───────────────────────────────────────────
@router.get("/productos", response_model=List[ProductOut], tags=["Productos"])
def listar_productos(animal: Optional[str] = None, categoria: Optional[str] = None, db: Session = Depends(get_db)):
    return product_service.list_products(db, animal, categoria)

@router.get("/productos/{product_id}", response_model=ProductOut, tags=["Productos"])
def obtener_producto(product_id: int, db: Session = Depends(get_db)):
    try:
        return product_service.get_product(db, product_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/productos", response_model=ProductOut, tags=["Productos"])
def crear_producto(data: ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_product(db, data)

@router.delete("/productos/{product_id}", tags=["Productos"])
def eliminar_producto(product_id: int, db: Session = Depends(get_db)):
    try:
        product_service.delete_product(db, product_id)
        return {"mensaje": "Producto eliminado"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ─── SUSCRIPCIONES ───────────────────────────────────────
@router.post("/suscripciones/{user_id}", response_model=SubscriptionOut, tags=["Suscripciones"])
def crear_suscripcion(user_id: int, data: SubscriptionCreate, db: Session = Depends(get_db)):
    return subscription_service.create_subscription(db, user_id, data)

@router.get("/suscripciones/{user_id}", response_model=List[SubscriptionOut], tags=["Suscripciones"])
def mis_suscripciones(user_id: int, db: Session = Depends(get_db)):
    return subscription_service.get_user_subscriptions(db, user_id)

@router.put("/suscripciones/{sub_id}/cancelar/{user_id}", tags=["Suscripciones"])
def cancelar(sub_id: int, user_id: int, db: Session = Depends(get_db)):
    try:
        subscription_service.cancel_subscription(db, sub_id, user_id)
        return {"mensaje": "Suscripción cancelada"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/suscripciones/{sub_id}/pausar/{user_id}", tags=["Suscripciones"])
def pausar(sub_id: int, user_id: int, db: Session = Depends(get_db)):
    try:
        subscription_service.pause_subscription(db, sub_id, user_id)
        return {"mensaje": "Suscripción pausada"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ─── CHATBOT ─────────────────────────────────────────────
@router.post("/chat", tags=["Chatbot"])
async def chat(data: dict):
    N8N_URL = "https://lash21.app.n8n.cloud/webhook/b69eea22-7562-4936-a4d0-a9386a4de1fe/chat"
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.post(N8N_URL, json={
                "message": data.get("message", ""),
                "sessionId": data.get("sessionId", "default")
            })
            result = res.json()
            text = result.get("output") or result.get("text") or result.get("message") or result.get("response") or str(result)
            return {"response": text}
    except Exception as e:
        return {"response": f"Error: {str(e)}"}


# ─── CARRITO ─────────────────────────────────────────────
from app.models.carrito_model import Carrito
from app.models.pedido_model import Pedido, PedidoItem
from app.models.pago_model import Pago, EstadoPagoEnum
from app.schemas.carrito_schema import CarritoAdd, CarritoOut
from app.schemas.pedido_schema import PedidoCreate, PedidoOut
import mercadopago

MP_ACCESS_TOKEN = "APP_USR-7874126992591002-050319-c3357f89cedc4385e6c078e64bbafb40-3374900339"

@router.get("/carrito/{user_id}", tags=["Carrito"])
def get_carrito(user_id: int, db: Session = Depends(get_db)):
    items = db.query(Carrito).filter(Carrito.user_id == user_id).all()
    result = []
    for item in items:
        from app.models.product_model import Product
        producto = db.query(Product).filter(Product.id == item.producto_id).first()
        result.append({
            "id": item.id,
            "producto_id": item.producto_id,
            "cantidad": item.cantidad,
            "nombre": producto.nombre if producto else "",
            "precio": producto.precio if producto else 0,
            "categoria": producto.categoria if producto else "",
            "subtotal": (producto.precio if producto else 0) * item.cantidad
        })
    return result

@router.post("/carrito/{user_id}", tags=["Carrito"])
def add_carrito(user_id: int, data: CarritoAdd, db: Session = Depends(get_db)):
    existing = db.query(Carrito).filter(
        Carrito.user_id == user_id,
        Carrito.producto_id == data.producto_id
    ).first()
    if existing:
        existing.cantidad += data.cantidad
        db.commit()
        db.refresh(existing)
        return existing
    item = Carrito(user_id=user_id, producto_id=data.producto_id, cantidad=data.cantidad)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.delete("/carrito/{user_id}/{item_id}", tags=["Carrito"])
def remove_carrito(user_id: int, item_id: int, db: Session = Depends(get_db)):
    item = db.query(Carrito).filter(Carrito.id == item_id, Carrito.user_id == user_id).first()
    if item:
        db.delete(item)
        db.commit()
    return {"mensaje": "Eliminado"}

@router.delete("/carrito/{user_id}", tags=["Carrito"])
def clear_carrito(user_id: int, db: Session = Depends(get_db)):
    db.query(Carrito).filter(Carrito.user_id == user_id).delete()
    db.commit()
    return {"mensaje": "Carrito vaciado"}

# ─── PAGOS MERCADOPAGO ────────────────────────────────────
@router.post("/pagos/crear/{user_id}", tags=["Pagos"])
async def crear_pago(user_id: int, data: PedidoCreate, db: Session = Depends(get_db)):
    items_carrito = db.query(Carrito).filter(Carrito.user_id == user_id).all()
    if not items_carrito:
        raise HTTPException(status_code=400, detail="Carrito vacio")

    from app.models.product_model import Product
    total = 0
    items_mp = []
    for item in items_carrito:
        producto = db.query(Product).filter(Product.id == item.producto_id).first()
        if producto:
            subtotal = producto.precio * item.cantidad
            total += subtotal
            items_mp.append({
                "id": str(producto.id),
                "title": producto.nombre,
                "quantity": item.cantidad,
                "unit_price": float(producto.precio),
                "currency_id": "MXN"
            })

    pedido = Pedido(
        user_id=user_id,
        total=total,
        direccion_entrega=data.direccion_entrega
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    try:
        sdk = mercadopago.SDK(MP_ACCESS_TOKEN)
        preference_data = {
            "items": items_mp,
            "back_urls": {
                "success": "https://exact-pried-plus.ngrok-free.dev/pago-exitoso",
                "failure": "https://exact-pried-plus.ngrok-free.dev/pago-fallido",
                "pending": "https://exact-pried-plus.ngrok-free.dev/pago-pendiente"
            },
            "auto_return": "approved",
            "external_reference": str(pedido.id)
        }
        preference = sdk.preference().create(preference_data)
        print("MP Response:", preference)

        if preference.get("status") != 201:
            raise HTTPException(status_code=400, detail=f"Error MP: {preference}")

        mp_preference_id = preference["response"]["id"]
        init_point = preference["response"]["init_point"]

        pedido.mp_preference_id = mp_preference_id
        db.commit()

        pago = Pago(
            user_id=user_id,
            pedido_id=pedido.id,
            monto=total,
            estado=EstadoPagoEnum.pendiente,
            metodo_pago="mercadopago"
        )
        db.add(pago)
        db.commit()

        return {
            "pedido_id": pedido.id,
            "total": total,
            "init_point": init_point,
            "preference_id": mp_preference_id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@router.get("/admin/suscripciones", tags=["Admin"])
def admin_suscripciones(db: Session = Depends(get_db)):
    from app.models.subscription_model import Subscription
    return db.query(Subscription).all()

@router.get("/admin/usuarios", tags=["Admin"])
def admin_usuarios(db: Session = Depends(get_db)):
    from app.models.user_model import User
    return db.query(User).all()

# ─── VERIFICACION PAGO ────────────────────────────────────
from app.services.email_service import generar_codigo, enviar_codigo_verificacion

codigos_pago = {}  # {user_id: codigo}

class CodigoPagoRequest(BaseModel):
    user_id: int
    email: str
    nombre: str

class VerificarCodigoPagoRequest(BaseModel):
    user_id: int
    codigo: str

@router.post("/auth/codigo-pago", tags=["Auth"])
def solicitar_codigo_pago(data: CodigoPagoRequest):
    codigo = generar_codigo()
    codigos_pago[data.user_id] = codigo
    enviar_codigo_verificacion(data.email, codigo, data.nombre)
    return {"mensaje": "Código enviado"}

@router.post("/auth/verificar-codigo-pago", tags=["Auth"])
def verificar_codigo_pago(data: VerificarCodigoPagoRequest):
    codigo_guardado = codigos_pago.get(data.user_id)
    if not codigo_guardado or codigo_guardado != data.codigo:
        raise HTTPException(status_code=400, detail="Código incorrecto")
    del codigos_pago[data.user_id]
    return {"mensaje": "Código verificado"}

# ─── PAGO SUSCRIPCION ─────────────────────────────────────
class SuscripcionPagoData(BaseModel):
    plan: str
    animal_tipo: str
    nombre_mascota: str

@router.post("/pagos/suscripcion/{user_id}", tags=["Pagos"])
async def pago_suscripcion(user_id: int, data: SuscripcionPagoData, db: Session = Depends(get_db)):
    PRECIOS = {"basico": 199.00, "estandar": 349.00, "premium": 549.00}
    precio = PRECIOS.get(data.plan, 199.00)
    try:
        sdk = mercadopago.SDK(MP_ACCESS_TOKEN)
        preference_data = {
            "items": [{
                "id": f"sub_{data.plan}",
                "title": f"Suscripcion {data.plan.capitalize()} PetCare — {data.nombre_mascota}",
                "quantity": 1,
                "unit_price": float(precio),
                "currency_id": "MXN"
            }],
            "back_urls": {
                "success": f"https://exact-pried-plus.ngrok-free.dev/pago-exitoso?tipo=suscripcion&user_id={user_id}&plan={data.plan}&animal={data.animal_tipo}&mascota={data.nombre_mascota}",
                "failure": "https://exact-pried-plus.ngrok-free.dev/pago-fallido",
                "pending": "https://exact-pried-plus.ngrok-free.dev/pago-pendiente"
            },
            "auto_return": "approved",
        }
        preference = sdk.preference().create(preference_data)
        if preference.get("status") != 201:
            raise HTTPException(status_code=400, detail="Error creando preferencia MP")
        return {"init_point": preference["response"]["init_point"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
